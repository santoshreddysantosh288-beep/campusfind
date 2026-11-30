import { Router } from 'express';
import { protect, adminOnly } from '../middleware/auth.js';
import { asyncHandler } from '../utils/asyncHandler.js';
import Item from '../models/Item.js';
import Claim from '../models/Claim.js';
import User from '../models/User.js';

const router = Router();
router.use(protect, adminOnly);
router.get('/stats', asyncHandler(async (req, res) => {
  const [users, items, lost, found, pendingClaims, resolved] = await Promise.all([
    User.countDocuments(), Item.countDocuments(), Item.countDocuments({ type: 'lost' }),
    Item.countDocuments({ type: 'found' }), Claim.countDocuments({ status: 'pending' }),
    Item.countDocuments({ status: { $in: ['claimed','resolved'] } })
  ]);
  res.json({ stats: { users, items, lost, found, pendingClaims, resolved } });
}));
router.get('/items', asyncHandler(async (req, res) => {
  const items = await Item.find().populate('owner', 'name email').sort({ createdAt: -1 }).limit(200);
  res.json({ items });
}));
router.get('/claims', asyncHandler(async (req, res) => {
  const claims = await Claim.find().populate('claimant', 'name email').populate('item', 'title owner').sort({ createdAt: -1 }).limit(200);
  res.json({ claims });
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
