-- Migration: Add role and is_active columns to users table
-- Date: 2025-12-29

-- Add role column (default: 'candidat')
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS role VARCHAR(20) DEFAULT 'candidat' CHECK (role IN ('candidat', 'admin'));

-- Add is_active column (default: true)
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT true;

-- Create index for faster role-based queries
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

-- Create index for active users
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

-- Update existing users to be active by default
UPDATE users SET is_active = true WHERE is_active IS NULL;

-- Optional: Create a default admin user (change email and password as needed)
-- Password hash for 'Admin@2025' - CHANGE THIS IN PRODUCTION!
INSERT INTO users (nom, prenom, email, mot_de_passe_hash, role, is_active)
VALUES (
    'Admin',
    'System',
    'admin@smarthire.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYQYl.dQ4S6',
    'admin',
    true
)
ON CONFLICT (email) DO UPDATE SET role = 'admin';

COMMENT ON COLUMN users.role IS 'User role: candidat or admin';
COMMENT ON COLUMN users.is_active IS 'Whether the user account is active';

