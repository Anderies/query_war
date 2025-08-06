
# orm_app.py
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
import time

import statistics
import matplotlib.pyplot as plt
from tqdm import tqdm

engine = create_engine('sqlite:///orm_test.db')
Base = declarative_base()
Session = sessionmaker(bind=engine)

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String)
    price = Column(Integer)

def run_benchmark():
    insert_times, read_times, update_times, delete_times = [], [], [], []
    for trial in range(5):
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        total_insert, total_read, total_update, total_delete = 0, 0, 0, 0
        
        for uid in tqdm(range(1, 1001), desc=f"Trial {trial+1}/5", unit="user"):
            session = Session()
            # Insert
            start = time.time()
            for i in range(50):
                p = Product(name=f"User{uid}_Product{i}", description="desc", price=1000+i)
                session.add(p)
            session.commit()
            total_insert += time.time() - start

            # Read
            start = time.time()
            for _ in range(50):
                _ = session.query(Product).limit(10).all()
            total_read += time.time() - start

            # Update
            start = time.time()
            for i in range(50):
                product = session.query(Product).filter_by(name=f"User{uid}_Product{i}").first()
                if product:
                    product.price += 10
            session.commit()
            total_update += time.time() - start

            # Delete
            start = time.time()
            for i in range(50):
                product = session.query(Product).filter_by(name=f"User{uid}_Product{i}").first()
                if product:
                    session.delete(product)
            session.commit()
            total_delete += time.time() - start
            session.close()
        insert_times.append(total_insert)
        read_times.append(total_read)
        update_times.append(total_update)
        delete_times.append(total_delete)
        print(f"Percobaan {trial+1} selesai. Insert: {total_insert:.2f}s, Read: {total_read:.2f}s, Update: {total_update:.2f}s, Delete: {total_delete:.2f}s")

    print("\n=== Hasil Benchmark ORM (Rata-rata 5x) ===")
    print(f"Insert: {statistics.mean(insert_times):.2f} detik")
    print(f"Read  : {statistics.mean(read_times):.2f} detik")
    print(f"Update: {statistics.mean(update_times):.2f} detik")
    print(f"Delete: {statistics.mean(delete_times):.2f} detik")
    # Estimasi biaya (misal: 1 detik = $0.0001)
    total_cost = (statistics.mean(insert_times) + statistics.mean(read_times) + statistics.mean(update_times) + statistics.mean(delete_times)) * 0.0001
    print(f"Estimasi biaya (simulasi): ${total_cost:.4f}")

    # Plot per trial
    trials = list(range(1, 6))
    plt.figure(figsize=(12,8), dpi=200)
    plt.plot(trials, insert_times, marker='o', label='Insert')
    plt.plot(trials, read_times, marker='o', label='Read')
    plt.plot(trials, update_times, marker='o', label='Update')
    plt.plot(trials, delete_times, marker='o', label='Delete')
    plt.xlabel('Percobaan ke-')
    plt.ylabel('Waktu (detik)')
    plt.title('Waktu per Operasi per Percobaan (ORM)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig('orm_benchmark_plot.jpeg', format='jpeg', dpi=300)
    print('Plot disimpan sebagai orm_benchmark_plot.jpeg')
    # plt.show()  # Uncomment if you still want to display interactively

if __name__ == "__main__":
    run_benchmark()
