import { Router } from 'express';
import Claim from '../models/Claim.js';
import Item from '../models/Item.js';
import { protect } from '../middleware/auth.js';
import { asyncHandler } from '../utils/asyncHandler.js';

const router = Router();
router.get('/mine', protect, asyncHandler(async (req, res) => {
  const claims = await Claim.find({ claimant: req.user._id }).populate({ path: 'item', select: 'title type location status imageUrl' }).sort({ createdAt: -1 });
  res.json({ claims });
}));
router.get('/received', protect, asyncHandler(async (req, res) => {
  const owned = await Item.find({ owner: req.user._id }).distinct('_id');
  const claims = await Claim.find({ item: { $in: owned } }).populate('claimant', 'name email').populate('item', 'title type').sort({ createdAt: -1 });
  res.json({ claims });
}));
router.patch('/:id/review', protect, asyncHandler(async (req, res) => {
  const { status } = req.body;
  if (!['approved','rejected'].includes(status)) return res.status(400).json({ message: 'Status must be approved or rejected.' });
  const claim = await Claim.findById(req.params.id).populate('item');
  if (!claim) return res.status(404).json({ message: 'Claim not found.' });
  if (String(claim.item.owner) !== String(req.user._id) && req.user.role !== 'admin') return res.status(403).json({ message: 'Only the listing owner can review this claim.' });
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
export default router;
