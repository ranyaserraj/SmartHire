-- Migration: Ajout de la table favorites pour le système de favoris
-- Date: 2025-12-28

-- Créer la table favorites
CREATE TABLE IF NOT EXISTS favorites (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_offer_id INTEGER NOT NULL REFERENCES scraped_offers(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_user_job_favorite UNIQUE (user_id, job_offer_id)
);

-- Créer des index pour améliorer les performances
CREATE INDEX IF NOT EXISTS idx_favorites_user_id ON favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_job_offer_id ON favorites(job_offer_id);
CREATE INDEX IF NOT EXISTS idx_favorites_created_at ON favorites(created_at);

-- Commentaires
COMMENT ON TABLE favorites IS 'Table pour stocker les offres d''emploi favorites des utilisateurs';
COMMENT ON COLUMN favorites.user_id IS 'ID de l''utilisateur';
COMMENT ON COLUMN favorites.job_offer_id IS 'ID de l''offre d''emploi';
COMMENT ON COLUMN favorites.created_at IS 'Date d''ajout aux favoris';

