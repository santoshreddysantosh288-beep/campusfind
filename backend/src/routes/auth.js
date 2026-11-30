import { Router } from 'express';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import User from '../models/User.js';
import { protect } from '../middleware/auth.js';
import { asyncHandler } from '../utils/asyncHandler.js';

const router = Router();
const cookieOptions = () => ({
  httpOnly: true, secure: process.env.COOKIE_SECURE === 'true',
  sameSite: 'lax', path: '/',
  maxAge: 7 * 24 * 60 * 60 * 1000
});
const safeUser = user => ({ id: user._id, name: user.name, email: user.email, role: user.role });
function issueToken(user, res) {
  const token = jwt.sign({ id: user._id }, process.env.JWT_SECRET, { expiresIn: process.env.JWT_EXPIRES_IN || '7d' });
  res.cookie('campusfind_token', token, cookieOptions());
}

router.post('/register', asyncHandler(async (req, res) => {
  const { name, email, password } = req.body;
  if (!name?.trim() || !email?.trim() || !password) return res.status(400).json({ message: 'Name, email and password are required.' });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return res.status(400).json({ message: 'Enter a valid email address.' });
  if (password.length < 8) return res.status(400).json({ message: 'Password must be at least 8 characters.' });
  const exists = await User.findOne({ email: email.toLowerCase() });
  if (exists) return res.status(409).json({ message: 'An account with this email already exists.' });
  const user = await User.create({ name: name.trim(), email: email.toLowerCase(), passwordHash: await bcrypt.hash(password, 12) });
  issueToken(user, res);
  res.status(201).json({ user: safeUser(user) });
}));

router.post('/login', asyncHandler(async (req, res) => {
  const { email, password } = req.body;
  const user = await User.findOne({ email: (email || '').toLowerCase() }).select('+passwordHash');
  if (!user || !user.isActive || !(await bcrypt.compare(password || '', user.passwordHash))) {
    return res.status(401).json({ message: 'Email or password is incorrect.' });
  }
  issueToken(user, res);
  res.json({ user: safeUser(user) });
}));

router.post('/logout', (req, res) => {
  res.clearCookie('campusfind_token', { httpOnly: true, secure: process.env.COOKIE_SECURE === 'true', sameSite: 'lax', path: '/' });
  res.json({ message: 'Logged out successfully.' });
});

router.get('/me', protect, (req, res) => res.json({ user: safeUser(req.user) }));
export default router;
