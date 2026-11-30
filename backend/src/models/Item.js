import mongoose from 'mongoose';

const itemSchema = new mongoose.Schema({
  title: { type: String, required: true, trim: true, maxlength: 100 },
  type: { type: String, enum: ['lost', 'found'], required: true, index: true },
  category: { type: String, required: true, enum: ['Electronics', 'ID & Cards', 'Bags', 'Books & Stationery', 'Clothing', 'Accessories', 'Keys', 'Other'] },
  description: { type: String, required: true, trim: true, maxlength: 1500 },
  location: { type: String, required: true, trim: true, maxlength: 120 },
  dateOccurred: { type: Date, required: true, index: true },
  imageUrl: { type: String, default: '' },
  status: { type: String, enum: ['open', 'claimed', 'resolved', 'hidden'], default: 'open', index: true },
  owner: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true, index: true }
}, { timestamps: true });

itemSchema.index({ title: 'text', description: 'text', location: 'text' });
export default mongoose.model('Item', itemSchema);
