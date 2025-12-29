-- Migration: Ajout du champ favoris_count à la table scraped_offers
-- Date: 2025-12-28

-- Ajouter la colonne favoris_count
ALTER TABLE scraped_offers 
ADD COLUMN IF NOT EXISTS favoris_count INTEGER DEFAULT 0 NOT NULL;

-- Mettre à jour les comptes existants basés sur la table favorites
UPDATE scraped_offers 
SET favoris_count = (
    SELECT COUNT(*) 
    FROM favorites 
    WHERE favorites.job_offer_id = scraped_offers.id
);

-- Créer un index pour améliorer les performances
CREATE INDEX IF NOT EXISTS idx_scraped_offers_favoris_count ON scraped_offers(favoris_count);

-- Commentaire
COMMENT ON COLUMN scraped_offers.favoris_count IS 'Nombre d''utilisateurs ayant mis cette offre en favoris';

