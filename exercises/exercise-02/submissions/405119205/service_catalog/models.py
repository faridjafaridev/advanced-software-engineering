from .database import db


class Service(db.Model):
    __tablename__ = "services"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    category = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False)
    base_price = db.Column(db.Integer, nullable=False)
    estimated_duration = db.Column(db.Integer, nullable=False)
    is_available = db.Column(db.Boolean, nullable=False, default=True)

    __table_args__ = (
        db.CheckConstraint("base_price > 0", name="ck_services_base_price_positive"),
        db.CheckConstraint(
            "estimated_duration > 0", name="ck_services_duration_positive"
        ),
    )

    def __repr__(self):
        return f"<Service {self.id} {self.name}>"
