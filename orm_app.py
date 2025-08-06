
# orm_app.py
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
import time

import statistics
import matplotlib.pyplot as plt
from tqdm import tqdm

# Tambahan untuk mengukur CPU dan RAM
import psutil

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
    cpu_usages, ram_usages = [], []
    for trial in range(5):
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        total_insert, total_read, total_update, total_delete = 0, 0, 0, 0
        # Monitor CPU & RAM usage
        process = psutil.Process()
        cpu_samples = []
        ram_samples = []

        for uid in tqdm(range(1, 1001), desc=f"Trial {trial+1}/5", unit="user"):
            # Sample CPU and RAM usage
            cpu_samples.append(process.cpu_percent(interval=None))
            ram_samples.append(process.memory_info().rss / (1024 * 1024))  # MB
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
        # Calculate average CPU and RAM usage for this trial
        avg_cpu = sum(cpu_samples) / len(cpu_samples) if cpu_samples else 0
        avg_ram = sum(ram_samples) / len(ram_samples) if ram_samples else 0
        cpu_usages.append(avg_cpu)
        ram_usages.append(avg_ram)
        insert_times.append(total_insert)
        read_times.append(total_read)
        update_times.append(total_update)
        delete_times.append(total_delete)
        print(f"Percobaan {trial+1} selesai. Insert: {total_insert:.2f}s, Read: {total_read:.2f}s, Update: {total_update:.2f}s, Delete: {total_delete:.2f}s, CPU: {avg_cpu:.2f}%, RAM: {avg_ram:.2f} MB")

    print("\n=== Hasil Benchmark ORM (Rata-rata 5x) ===")
    print(f"Insert: {statistics.mean(insert_times):.2f} detik")
    print(f"Read  : {statistics.mean(read_times):.2f} detik")
    print(f"Update: {statistics.mean(update_times):.2f} detik")
    print(f"Delete: {statistics.mean(delete_times):.2f} detik")
    print(f"Avg CPU Usage: {statistics.mean(cpu_usages):.2f}%")
    print(f"Avg RAM Usage: {statistics.mean(ram_usages):.2f} MB")
    # Estimasi biaya berbasis CPU & RAM (simulasi)
    # Info hardware: 4 core, 8 thread, 8GB RAM
    cpu_threads = 8
    cpu_rate = 0.00005  # USD per core-second
    ram_rate = 0.0000007  # USD per MB-second
    # Total waktu eksekusi (detik)
    total_time = statistics.mean(insert_times) + statistics.mean(read_times) + statistics.mean(update_times) + statistics.mean(delete_times)
    avg_cpu = statistics.mean(cpu_usages)
    avg_ram = statistics.mean(ram_usages)
    # Estimasi biaya CPU dan RAM
    cpu_cost = (avg_cpu / 100) * total_time * cpu_threads * cpu_rate
    ram_cost = avg_ram * total_time * ram_rate
    total_cost = cpu_cost + ram_cost
    print(f"Estimasi biaya (simulasi, CPU+RAM): ${total_cost:.4f} (CPU: ${cpu_cost:.4f}, RAM: ${ram_cost:.4f})")

    # Plot per trial
    trials = list(range(1, 6))
    plt.figure(figsize=(12,8), dpi=200)
    plt.plot(trials, insert_times, marker='o', label='Insert')
    plt.plot(trials, read_times, marker='o', label='Read')
    plt.plot(trials, update_times, marker='o', label='Update')
    plt.plot(trials, delete_times, marker='o', label='Delete')
    plt.plot(trials, cpu_usages, marker='o', label='CPU Usage (%)')
    plt.plot(trials, ram_usages, marker='o', label='RAM Usage (MB)')
    plt.xlabel('Percobaan ke-')
    plt.ylabel('Waktu (detik) / CPU (%) / RAM (MB)')
    plt.title('Waktu, CPU, dan RAM per Percobaan (ORM)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig('orm_benchmark_plot.jpeg', format='jpeg', dpi=300)
    print('Plot disimpan sebagai orm_benchmark_plot.jpeg')
    # plt.show()  # Uncomment if you still want to display interactively

if __name__ == "__main__":
    run_benchmark()
