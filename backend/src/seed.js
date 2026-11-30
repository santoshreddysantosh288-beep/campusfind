import 'dotenv/config';
import bcrypt from 'bcryptjs';
import { connectDB } from './config/db.js';
import User from './models/User.js';
import Item from './models/Item.js';

if (process.env.NODE_ENV === 'production') {
  throw new Error('The development seed script cannot run in production.');
}
const adminEmail = process.env.SEED_ADMIN_EMAIL?.trim().toLowerCase();
const adminPassword = process.env.SEED_ADMIN_PASSWORD;
const studentEmail = process.env.SEED_STUDENT_EMAIL?.trim().toLowerCase();
const studentPassword = process.env.SEED_STUDENT_PASSWORD;
if (!adminEmail || !adminPassword || !studentEmail || !studentPassword) {
  throw new Error('Set SEED_ADMIN_EMAIL, SEED_ADMIN_PASSWORD, SEED_STUDENT_EMAIL and SEED_STUDENT_PASSWORD in backend/.env before seeding.');
}
await connectDB();
let admin = await User.findOne({ email: adminEmail });
if (!admin) admin = await User.create({ name: 'CampusFind Admin', email: adminEmail, passwordHash: await bcrypt.hash(adminPassword, 12), role: 'admin' });
let student = await User.findOne({ email: studentEmail });
if (!student) student = await User.create({ name: 'Demo Student', email: studentEmail, passwordHash: await bcrypt.hash(studentPassword, 12) });

if (await Item.countDocuments() === 0) {
  const samples = [
    ['Black wireless headphones','Electronics','Found near the central library entrance.','Central Library','found',-1],
    ['Blue student ID card','ID & Cards','Blue card in a transparent holder.','Cafeteria','found',-2],
    ['Engineering mathematics notebook','Books & Stationery','A ruled notebook with handwritten equations.','Block B, Room 204','lost',-3],
    ['Grey laptop sleeve','Bags','Grey padded sleeve, 14-inch size.','Computer Lab 2','found',-4],
    ['Silver water bottle','Other','Metal bottle with a small mountain sticker.','Sports Complex','lost',-5],
    ['USB-C charging adapter','Electronics','White 65W adapter, no cable.','Innovation Hub','found',-6],
    ['Black umbrella','Accessories','Compact umbrella with curved handle.','Main Auditorium','lost',-7],
    ['Set of three keys','Keys','Keys on a green fabric keychain.','Parking Area','found',-8],
    ['Blue hoodie','Clothing','Navy blue hoodie, medium size.','Student Lounge','lost',-9],
    ['Calculator','Electronics','Scientific calculator with initials on the back.','Block A, Room 101','found',-10]
  ];
  await Item.insertMany(samples.map(([title,category,description,location,type,days]) => ({
    title, category, description, location, type, dateOccurred: new Date(Date.now()+days*86400000),
    owner: student._id, status: 'open'
  })));
}
console.log(`Seed complete. Admin: ${adminEmail} | student: ${studentEmail}`);
process.exit(0);
