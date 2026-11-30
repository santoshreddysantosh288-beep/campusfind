import { Router } from 'express';
import { protect } from '../middleware/auth.js';
import { asyncHandler } from '../utils/asyncHandler.js';
import Item from '../models/Item.js';
import Claim from '../models/Claim.js';

const router = Router();
router.get('/summary', protect, asyncHandler(async (req, res) => {
  const [listings, claimsSent, claimsReceived, openListings] = await Promise.all([
    Item.find({ owner: req.user._id }).sort({ createdAt: -1 }),
    Claim.find({ claimant: req.user._id }).populate('item', 'title status type').sort({ createdAt: -1 }),
    Claim.find({ item: { $in: await Item.find({ owner: req.user._id }).distinct('_id') } }).populate('claimant', 'name').populate('item', 'title').sort({ createdAt: -1 }),
    Item.countDocuments({ owner: req.user._id, status: 'open' })
  ]);
  res.json({ listings, claimsSent, claimsReceived, stats: { totalListings: listings.length, openListings, claimsSent: claimsSent.length, claimsReceived: claimsReceived.length } });
}));
export default router;
