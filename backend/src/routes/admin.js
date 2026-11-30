import { Router } from 'express';
import { timingSafeEqual } from 'node:crypto';
import jwt from 'jsonwebtoken';
import { requireAdminAccess } from '../middleware/auth.js';
import { asyncHandler } from '../utils/asyncHandler.js';
import Item from '../models/Item.js';
import Claim from '../models/Claim.js';
import User from '../models/User.js';

const router = Router();
const adminCookieOptions = () => ({
  httpOnly: true,
  secure: process.env.COOKIE_SECURE === 'true',
  sameSite: 'strict',
  path: '/api/admin',
  maxAge: 4 * 60 * 60 * 1000
});

router.post('/unlock', asyncHandler(async (req, res) => {
  const expected = process.env.ADMIN_ACCESS_PASSWORD;
  if (!expected) return res.status(503).json({ message: 'Administrator access has not been configured.' });
  const supplied = typeof req.body.password === 'string' ? req.body.password : '';
  const expectedBytes = Buffer.from(expected, 'utf8');
  const suppliedBytes = Buffer.from(supplied, 'utf8');
  if (expectedBytes.length !== suppliedBytes.length || !timingSafeEqual(expectedBytes, suppliedBytes)) {
    return res.status(401).json({ message: 'The administrator passcode is incorrect.' });
  }

  const token = jwt.sign({ scope: 'campusfind-admin' }, process.env.JWT_SECRET, { expiresIn: '4h' });
  res.cookie('campusfind_admin_access', token, adminCookieOptions());
  res.json({ message: 'Administrator access granted.' });
}));

router.get('/session', requireAdminAccess, (req, res) => res.json({ unlocked: true }));
router.post('/lock', requireAdminAccess, (req, res) => {
  res.clearCookie('campusfind_admin_access', adminCookieOptions());
  res.json({ message: 'Administrator access locked.' });
});

router.use(requireAdminAccess);
router.get('/stats', asyncHandler(async (req, res) => {
  const [users, activeUsers, items, lost, found, pendingClaims, resolved] = await Promise.all([
    User.countDocuments(), User.countDocuments({ role: 'student', isActive: true }), Item.countDocuments(), Item.countDocuments({ type: 'lost' }),
    Item.countDocuments({ type: 'found' }), Claim.countDocuments({ status: 'pending' }),
    Item.countDocuments({ status: { $in: ['claimed','resolved'] } })
  ]);
  res.json({ stats: { users, activeUsers, items, lost, found, pendingClaims, resolved } });
}));
router.get('/items', asyncHandler(async (req, res) => {
  const items = await Item.find().populate('owner', 'name email').sort({ createdAt: -1 }).limit(200);
  res.json({ items });
}));
router.get('/claims', asyncHandler(async (req, res) => {
  const claims = await Claim.find().populate('claimant', 'name email').populate('item', 'title owner').sort({ createdAt: -1 }).limit(200);
  res.json({ claims });
}));
router.patch('/claims/:id/review', asyncHandler(async (req, res) => {
  const { status } = req.body;
  if (!['approved', 'rejected'].includes(status)) return res.status(400).json({ message: 'Status must be approved or rejected.' });
  const claim = await Claim.findById(req.params.id).populate('item');
  if (!claim || !claim.item) return res.status(404).json({ message: 'Claim or listing not found.' });
  if (claim.status !== 'pending') return res.status(400).json({ message: 'This claim has already been reviewed.' });

  claim.status = status;
  claim.reviewedAt = new Date();
  await claim.save();
  if (status === 'approved') {
    claim.item.status = 'claimed';
    await claim.item.save();
    await Claim.updateMany({ item: claim.item._id, _id: { $ne: claim._id }, status: 'pending' }, { status: 'rejected', reviewedAt: new Date() });
  }
  res.json({ claim });
}));
router.get('/users', asyncHandler(async (req, res) => {
  const users = await User.find().select('name email role isActive createdAt').sort({ createdAt: -1 }).limit(200);
  res.json({ users });
}));
router.patch('/users/:id/status', asyncHandler(async (req, res) => {
  if (typeof req.body.isActive !== 'boolean') return res.status(400).json({ message: 'Account status must be active or suspended.' });
  const user = await User.findById(req.params.id);
  if (!user) return res.status(404).json({ message: 'User not found.' });
  if (user.role !== 'student') return res.status(403).json({ message: 'Administrator accounts cannot be changed here.' });
  user.isActive = req.body.isActive;
  await user.save();
  res.json({ user: { id: user._id, name: user.name, email: user.email, role: user.role, isActive: user.isActive } });
}));
router.patch('/items/:id/status', asyncHandler(async (req, res) => {
  const allowed = ['open','claimed','resolved','hidden'];
  if (!allowed.includes(req.body.status)) return res.status(400).json({ message: 'Invalid listing status.' });
  const item = await Item.findByIdAndUpdate(req.params.id, { status: req.body.status }, { new: true });
  if (!item) return res.status(404).json({ message: 'Listing not found.' });
  res.json({ item });
}));
router.delete('/items/:id', asyncHandler(async (req, res) => {
  const item = await Item.findByIdAndDelete(req.params.id);
  if (!item) return res.status(404).json({ message: 'Listing not found.' });
  await Claim.deleteMany({ item: item._id });
  res.json({ message: 'Listing and related claims deleted.' });
}));
export default router;
