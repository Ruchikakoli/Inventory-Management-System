
import database
from dashboard import run_app


def main():

    print("===================================")
    print(" INVENTORY MANAGEMENT SYSTEM")
    print("===================================")

    # Test Database Connectivity
    conn = database.connect_db()
    print("Database Connected Successfully!")
    print("Products Table Ready!")
    print("Stock Movements Table Ready!")

    conn.close()

    print("Starting Desktop Application...")

    # Start Tkinter GUI
    run_app()


if __name__ == "__main__":
    main()
