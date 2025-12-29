from sqlalchemy import Column, Integer, ForeignKey, DateTime, func, UniqueConstraint
from sqlalchemy.orm import relationship
from ..database import Base


class Favorite(Base):
    """
    Modèle pour stocker les offres d'emploi favorites des utilisateurs
    """
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_offer_id = Column(Integer, ForeignKey("scraped_offers.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relations
    user = relationship("User", backref="favorites")
    job_offer = relationship("ScrapedOffer", backref="favorited_by")

    # Contrainte unique pour éviter les doublons
    __table_args__ = (
        UniqueConstraint('user_id', 'job_offer_id', name='unique_user_job_favorite'),
    )

    def __repr__(self):
        return f"<Favorite(id={self.id}, user_id={self.user_id}, job_offer_id={self.job_offer_id})>"

