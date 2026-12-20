"""Fill the database with demo data:  python -m scripts.seed"""
from app.db.session import SessionLocal
from app.domain.exceptions import EmailAlreadyRegistered
from app.repositories.sqlalchemy_repo import SqlAlchemyPaperRepository, SqlAlchemyUserRepository
from app.services.auth_service import AuthService
from app.services.paper_service import PaperService

DEMO = [
    ("Mining Frequent Patterns without Candidate Generation", 2000, ["Jiawei Han", "Jian Pei"],
     ["data-mining", "association-rules"]),
    ("Attention Is All You Need", 2017, ["Ashish Vaswani", "Noam Shazeer"], ["nlp", "transformers"]),
    ("A Survey on Clustering Algorithms", 2015, ["Ali Rezaei"], ["data-mining", "clustering"]),
    ("Deep Learning for Anomaly Detection", 2021, ["Sara Ahmadi", "Ali Rezaei"],
     ["deep-learning", "anomaly-detection"]),
]

with SessionLocal() as db:
    auth = AuthService(SqlAlchemyUserRepository(db))
    try:
        user = auth.register("demo@example.com", "demo-password")
    except EmailAlreadyRegistered:
        user = SqlAlchemyUserRepository(db).get_by_email("demo@example.com")
    papers = PaperService(SqlAlchemyPaperRepository(db))
    for title, year, authors, tags in DEMO:
        papers.create(owner_id=user.id, title=title, year=year, authors=authors, tags=tags)
    print("Seeded. Login: demo@example.com / demo-password")
