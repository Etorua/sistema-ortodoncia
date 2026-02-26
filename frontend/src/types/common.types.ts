// Tipos TypeScript para el sistema de ortodoncia

export interface User {
  id: string;
  username: string;
  email: string;
  firstName: string;
  lastName: string;
  role: 'admin' | 'doctor' | 'receptionist' | 'patient';
  profilePicture?: string;
  birthDate?: string;
  gender?: 'M' | 'F' | 'O';
  phone?: string;
  mobile?: string;
  street?: string;
  neighborhood?: string;
  city?: string;
  state?: string;
  postalCode?: string;
  country?: string;
  professionalLicense?: string;
  specialties?: Specialty[];
  receiveNotifications: boolean;
  language: string;
  timezone: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface Specialty {
  id: string;
  name: string;
  description?: string;
  color: string;
  isActive: boolean;
}

export interface Patient {
  id: string;
  user: User;
  medicalHistory?: string;
  allergies?: string;
  currentMedications?: string;
  emergencyContactName?: string;
  emergencyContactPhone?: string;
  referredBy?: string;
  insuranceProvider?: string;
  insuranceNumber?: string;
  notes?: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface Appointment {
  id: string;
  patient: Patient;
  doctor: User;
  title: string;
  description?: string;
  appointmentDate: string;
  startTime: string;
  endTime: string;
  duration: number;
  status: 'scheduled' | 'confirmed' | 'in_progress' | 'completed' | 'cancelled' | 'no_show';
  appointmentType: string;
  room?: string;
  notes?: string;
  reminderSent: boolean;
  createdBy: User;
  createdAt: string;
  updatedAt: string;
}

export interface Treatment {
  id: string;
  patient: Patient;
  doctor: User;
  name: string;
  description: string;
  category: string;
  status: 'planned' | 'in_progress' | 'completed' | 'paused' | 'cancelled';
  startDate?: string;
  endDate?: string;
  estimatedCost: number;
  actualCost?: number;
  sessions: TreatmentSession[];
  notes?: string;
  createdAt: string;
  updatedAt: string;
}

export interface TreatmentSession {
  id: string;
  treatment: string;
  appointment: Appointment;
  notes: string;
  proceduresPerformed: string[];
  materialsUsed: MaterialUsed[];
  nextSteps?: string;
  createdAt: string;
  updatedAt: string;
}

export interface MaterialUsed {
  material: InventoryItem;
  quantity: number;
  cost: number;
}

export interface Invoice {
  id: string;
  patient: Patient;
  invoiceNumber: string;
  issueDate: string;
  dueDate: string;
  status: 'draft' | 'sent' | 'paid' | 'overdue' | 'cancelled';
  subtotal: number;
  tax: number;
  discount: number;
  total: number;
  items: InvoiceItem[];
  paymentMethod?: string;
  paidDate?: string;
  notes?: string;
  createdBy: User;
  createdAt: string;
  updatedAt: string;
}

export interface InvoiceItem {
  id: string;
  description: string;
  quantity: number;
  unitPrice: number;
  total: number;
  treatment?: Treatment;
}

export interface Budget {
  id: string;
  patient: Patient;
  budgetNumber: string;
  issueDate: string;
  validUntil: string;
  status: 'draft' | 'sent' | 'accepted' | 'rejected' | 'expired';
  subtotal: number;
  tax: number;
  discount: number;
  total: number;
  items: BudgetItem[];
  notes?: string;
  acceptedDate?: string;
  createdBy: User;
  createdAt: string;
  updatedAt: string;
}

export interface BudgetItem {
  id: string;
  description: string;
  quantity: number;
  unitPrice: number;
  total: number;
  category: string;
}

export interface InventoryItem {
  id: string;
  name: string;
  description?: string;
  category: InventoryCategory;
  brand?: string;
  model?: string;
  sku: string;
  barcode?: string;
  currentStock: number;
  minStock: number;
  maxStock?: number;
  unitCost: number;
  unitPrice: number;
  unit: string;
  supplier?: Supplier;
  expirationDate?: string;
  location?: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface InventoryCategory {
  id: string;
  name: string;
  description?: string;
  parentCategory?: string;
  isActive: boolean;
}

export interface Supplier {
  id: string;
  name: string;
  contactName?: string;
  email?: string;
  phone?: string;
  address?: string;
  city?: string;
  state?: string;
  country?: string;
  paymentTerms?: string;
  notes?: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface Campaign {
  id: string;
  name: string;
  description?: string;
  type: 'email' | 'sms' | 'whatsapp';
  status: 'draft' | 'scheduled' | 'sending' | 'sent' | 'paused' | 'cancelled';
  targetAudience: string;
  recipients: Patient[];
  subject?: string;
  message: string;
  scheduledDate?: string;
  sentDate?: string;
  openRate?: number;
  clickRate?: number;
  createdBy: User;
  createdAt: string;
  updatedAt: string;
}

// Tipos para formularios y API
export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterData extends LoginCredentials {
  email: string;
  firstName: string;
  lastName: string;
  role: User['role'];
}

export interface ApiResponse<T> {
  results?: T;
  data?: T;
  count?: number;
  next?: string;
  previous?: string;
  message?: string;
  error?: string;
}

export interface PaginationParams {
  page?: number;
  pageSize?: number;
  search?: string;
  ordering?: string;
}

export interface ApiError {
  message: string;
  status: number;
  details?: any;
}

// Tipos para el estado de la aplicación
export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
}

export interface NotificationState {
  open: boolean;
  message: string;
  severity: 'success' | 'error' | 'warning' | 'info';
}

// Tipos para componentes
export interface TableColumn<T = any> {
  id: keyof T | 'actions';
  label: string;
  minWidth?: number;
  align?: 'right' | 'left' | 'center';
  format?: (value: any) => string;
  sortable?: boolean;
}

export interface SelectOption {
  value: string | number;
  label: string;
  disabled?: boolean;
}

export interface FormField {
  name: string;
  label: string;
  type: 'text' | 'email' | 'password' | 'number' | 'date' | 'select' | 'textarea' | 'checkbox';
  required?: boolean;
  options?: SelectOption[];
  validation?: any;
}