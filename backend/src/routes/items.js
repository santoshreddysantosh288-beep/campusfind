import { Router } from 'express';
import multer from 'multer';
import path from 'node:path';
import fs from 'node:fs';
import { v2 as cloudinary } from 'cloudinary';
import Item from '../models/Item.js';
import Claim from '../models/Claim.js';
import { protect } from '../middleware/auth.js';
import { asyncHandler } from '../utils/asyncHandler.js';

const router = Router();
const uploadDir = path.resolve('uploads');
fs.mkdirSync(uploadDir, { recursive: true });
const cloudinaryConfigured = Boolean(process.env.CLOUDINARY_CLOUD_NAME && process.env.CLOUDINARY_API_KEY && process.env.CLOUDINARY_API_SECRET);
if (cloudinaryConfigured) cloudinary.config({
  cloud_name: process.env.CLOUDINARY_CLOUD_NAME,
  api_key: process.env.CLOUDINARY_API_KEY,
  api_secret: process.env.CLOUDINARY_API_SECRET,
  secure: true
});
const storage = cloudinaryConfigured ? multer.memoryStorage() : multer.diskStorage({
  destination: (req, file, cb) => cb(null, uploadDir),
  filename: (req, file, cb) => cb(null, `${Date.now()}-${Math.round(Math.random()*1e9)}${path.extname(file.originalname).toLowerCase()}`)
});
const upload = multer({
  storage, limits: { fileSize: 5 * 1024 * 1024 },
  fileFilter: (req, file, cb) => {
    if (/^image\/(jpeg|png|webp|gif)$/.test(file.mimetype)) cb(null, true);
    else cb(new Error('Only image files are allowed'));
  }
});

async function saveImage(file) {
  if (!file) return '';
  if (cloudinaryConfigured) {
    const uploaded = await new Promise((resolve, reject) => {
      const stream = cloudinary.uploader.upload_stream({ folder: 'campusfind/listings', resource_type: 'image' }, (error, result) => {
        if (error) reject(error);
        else resolve(result);
      });
      stream.end(file.buffer);
    });
    return uploaded.secure_url;
  }
  if (process.env.NODE_ENV === 'production') {
    const error = new Error('Cloudinary image storage is not configured.');
    error.statusCode = 503;
    throw error;
  }
  const filename = `${Date.now()}-${Math.round(Math.random()*1e9)}${path.extname(file.originalname).toLowerCase()}`;
  await fs.promises.writeFile(path.join(uploadDir, filename), file.buffer);
  return `/uploads/${filename}`;
}

router.get('/', asyncHandler(async (req, res) => {
  const { q, type, category, location, status = 'open', sort = 'newest' } = req.query;
  const filter = { status: status === 'all' ? { $ne: 'hidden' } : status };
  if (type && ['lost', 'found'].includes(type)) filter.type = type;
  if (category) filter.category = category;
  if (location) filter.location = { $regex: location, $options: 'i' };
  if (q) filter.$or = [
    { title: { $regex: q, $options: 'i' } },
    { description: { $regex: q, $options: 'i' } },
    { location: { $regex: q, $options: 'i' } }
  ];
  const sortOrder = sort === 'oldest' ? { dateOccurred: 1 } : sort === 'title' ? { title: 1 } : { dateOccurred: -1 };
  const items = await Item.find(filter).populate('owner', 'name').sort(sortOrder).limit(100);
  res.json({ items });
}));

router.get('/:id', asyncHandler(async (req, res) => {
  // Public item details only need the owner's display name; never expose their email.
  const item = await Item.findById(req.params.id).populate('owner', 'name');
  if (!item || item.status === 'hidden') return res.status(404).json({ message: 'Listing not found.' });
  res.json({ item });
}));

router.post('/', protect, upload.single('image'), asyncHandler(async (req, res) => {
  const { title, type, category, description, location, dateOccurred } = req.body;
  if (!title?.trim() || !description?.trim() || !location?.trim() || !dateOccurred || !['lost','found'].includes(type) || !category) {
    return res.status(400).json({ message: 'Complete all required listing fields.' });
  }
  const item = await Item.create({
    title: title.trim(), type, category, description: description.trim(), location: location.trim(),
    dateOccurred: new Date(dateOccurred), imageUrl: await saveImage(req.file), owner: req.user._id
  });
  res.status(201).json({ item });
}));

router.patch('/:id', protect, upload.single('image'), asyncHandler(async (req, res) => {
  const item = await Item.findById(req.params.id);
  if (!item) return res.status(404).json({ message: 'Listing not found.' });
  if (String(item.owner) !== String(req.user._id) && req.user.role !== 'admin') return res.status(403).json({ message: 'You can only edit your own listing.' });
  const allowed = ['title','type','category','description','location','dateOccurred'];
  for (const key of allowed) if (req.body[key] !== undefined) item[key] = req.body[key];
  if (req.file) item.imageUrl = await saveImage(req.file);
  await item.save();
  res.json({ item });
}));

router.delete('/:id', protect, asyncHandler(async (req, res) => {
  const item = await Item.findById(req.params.id);
  if (!item) return res.status(404).json({ message: 'Listing not found.' });
  if (String(item.owner) !== String(req.user._id) && req.user.role !== 'admin') return res.status(403).json({ message: 'You can only delete your own listing.' });
  await Claim.deleteMany({ item: item._id });
  await item.deleteOne();
  res.json({ message: 'Listing deleted.' });
}));

router.post('/:id/claims', protect, asyncHandler(async (req, res) => {
  const item = await Item.findById(req.params.id);
  if (!item || item.status !== 'open') return res.status(404).json({ message: 'This listing is not available for claims.' });
  if (String(item.owner) === String(req.user._id)) return res.status(400).json({ message: 'You cannot claim your own listing.' });
  if (!req.body.message?.trim()) return res.status(400).json({ message: 'Please explain why this item belongs to you.' });
  const claim = await Claim.create({ item: item._id, claimant: req.user._id, message: req.body.message.trim(), evidence: (req.body.evidence || '').trim() });
  res.status(201).json({ claim });
}));

export default router;
