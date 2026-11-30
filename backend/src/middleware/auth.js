import jwt from 'jsonwebtoken';
import User from '../models/User.js';

export async function protect(req, res, next) {
  try {
    const token = req.cookies?.campusfind_token || (req.headers.authorization || '').replace(/^Bearer\s+/i, '');
    if (!token) return res.status(401).json({ message: 'Please log in to continue.' });
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    const user = await User.findById(decoded.id);
    if (!user || !user.isActive) return res.status(401).json({ message: 'Account not available.' });
    req.user = user;
    next();
  } catch {
    return res.status(401).json({ message: 'Invalid or expired session.' });
  }
}

export function adminOnly(req, res, next) {
  if (req.user?.role !== 'admin') return res.status(403).json({ message: 'Administrator access required.' });
  next();
}

export function requireAdminAccess(req, res, next) {
  try {
    const token = req.cookies?.campusfind_admin_access;
    if (!token) return res.status(401).json({ message: 'Enter the administrator passcode to continue.' });
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    if (decoded.scope !== 'campusfind-admin') throw new Error('Invalid administrator session.');
    req.adminAccess = true;
    next();
  } catch {
    return res.status(401).json({ message: 'Administrator access expired. Enter the passcode again.' });
  }
}
