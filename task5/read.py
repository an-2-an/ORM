from typing import List
from typing import Optional
from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy import create_engine, Column, Table
from sqlalchemy.orm import Session
from sqlalchemy import select, func, desc, distinct

import datetime


class Base(DeclarativeBase):
    pass


class Country(Base):
    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))

    payments: Mapped[list["Payment"]] = relationship(back_populates="country")
    
    jobs: Mapped[list["Job"]] = relationship(back_populates="countries", secondary='payments', viewonly=True)

    def __repr__(self):
        return '<' + self.name + '>'

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    job: Mapped[str] = mapped_column(String(100))

    payments: Mapped[list["Payment"]] = relationship(back_populates="job")
    
    countries: Mapped[list["Country"]] = relationship(back_populates="jobs", secondary='payments', viewonly=True)

    def __repr__(self):
        return '<<' + self.job + '>>'

class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    rating: Mapped[float] 
    payment: Mapped[float] 
    timestamp: Mapped[datetime.datetime]
    
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"))
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"))

    country: Mapped["Country"] = relationship(back_populates="payments")
    job: Mapped["Job"] = relationship(back_populates="payments")

    def __repr__(self):
        return f'<<<id={self.id} ${self.payment:,.2f}>>>'
    
engine = create_engine("sqlite:///staff_2.0.sqlite3", echo=False)
session = Session(engine)


if __name__ == '__main__':
    # statement = select(Country).where(Country.name == 'United States')
    # country = session.execute(statement).scalar_one_or_none()
    # print(country)
    
    # statement = select(func.sum(Payment.payment)).where(Payment.country_id == country.id)
    # print(session.execute(statement).scalar_one())
    
    # statement = (
    #     select(func.sum(Payment.payment))
    #     .select_from(Payment)
    #     .join(Country)
    #     .where(Country.name == 'United States')
    #     # .group_by(Country.id)
    #     )
    
    # print(session.execute(statement).scalar_one())
    
    statement = (
        select(Country.name, func.group_concat(distinct(Job.job)))
        .join(Country.jobs)
        .group_by(Country.id)
        .order_by(Country.name)
    )
    
    for t in session.execute(statement):
        print(t)
