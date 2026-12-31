import sqlite3
from cryptography.fernet import Fernet
import os

if os.path.exists("secret.key"):
    # If the key already exists, load it
    with open("secret.key", "rb") as file:
        key = file.read()

else:
    # no key exists, so create on
    key = Fernet.generate_key()

    # Save the key so we can use the same one next time
    with open("secret.key", "wb") as file:
        file.write(key)


fernet = Fernet(key)


# CREATING TABLE
conn = sqlite3.connect("passwords.db")
cursor = conn.cursor()


cursor.execute(""" 
        CREATE TABLE IF NOT EXISTS passwords(
        id INTEGER PRIMARY KEY,
        website TEXT NOT NULL,
        username TEXT NOT NULL,
        password TEXT NOT NULL)
""")
conn.commit()


# ADD PASSWORDS FUNCTION
def Add_password(cursor, conn):
    website = input("Website: ").strip()
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    if not website or not username or not password:
        print("You cannot leave it empty")

    else:
        encrypted_password = fernet.encrypt(password.encode())
        cursor.execute(
            "INSERT INTO passwords (website, username, password) VALUES (?,?,?)",
            (website, username, encrypted_password))

        conn.commit()
        print("Password stored!")


# VIEWING PAAWORDS
def View_password(cursor):
    print("**** PASSWORDS ****")
    cursor.execute(
        "SELECT id, website, username, password FROM passwords")
    rows = cursor.fetchall()

    if not rows:
        print("No passwords saved")

    else:
        for id, website, username, encrypted_password in rows:
            decrypted_password = fernet.decrypt(encrypted_password).decode()
            print(
                f"{id}. {website} \n username: {username} \n password: {decrypted_password}")


# SEARCHING PASSWORDS
def Search_password(cursor):
    website_name = input("Enter the name of the website: ").strip()

    cursor.execute("SELECT id, website, username, password FROM passwords WHERE website = ?",
                   (website_name,))

    result = cursor.fetchall()

    if not result:
        print("No account found")

    else:
        for id, website, username, encrypted_password in result:
            decrypted_password = fernet.decrypt(encrypted_password).decode()
            print(
                f"{id}. {website} \n username: {username} \n password: {decrypted_password}")


# UPDATING PASSWORDS
def Update_password(cursor, conn):
    # VIEWING THE PASSWORDS
    cursor.execute("SELECT id, website, username, password FROM passwords")
    rows = cursor.fetchall()

    if not rows:
        print("No passwords saved")

    else:
        for id, website, username, encrypted_password in rows:
            decrypted_password = fernet.decrypt(encrypted_password).decode()
            print(
                f"{id}. {website} \n username: {username} \n password: {decrypted_password}")

        # UPDATE FUNCTIONS
        try:
            update_password_id = int(input("Enter the accounts id: "))
        except ValueError:
            print("Please enter a valid id!")
            return

        new_username = input("New username: ").strip()
        new_password = input("New password: ").strip()

        if not new_username or not new_password:
            print("You cant leave this empty")

        else:
            encrypted_password = fernet.encrypt(new_password.encode())
            cursor.execute("""
                    UPDATE passwords
                    SET username = ?, password = ?
                    WHERE id = ?""",
                           (new_username, encrypted_password, update_password_id))

            conn.commit()
            if cursor.rowcount == 0:
                print("No account found!")

            else:
                print("Password updated")

# DELETE PASSWORD FUNCTION


def Delete_password(cursor, conn):
    # VIEWING PASSWORDS
    cursor.execute("SELECT id, website, username FROM passwords")
    rows = cursor.fetchall()

    if not rows:
        print("No passwords saved")

    else:
        for id, website, username in rows:
            print(f"{id}. {website} \n username: {username}")

        # DELETING ACTION
        try:
            delete_password = int(input("Enter the accounts id: "))
        except ValueError:
            print("Please enter a valid id!")
            return

        cursor.execute(
            "DELETE FROM passwords WHERE id = ?",
            (delete_password,))

        conn.commit()
        if cursor.rowcount == 0:
            print("No account found!")

        else:
            print("Password deleted")

# MAIN MENU


def Main(cursor, conn):
    while True:
        print("**** PASSWORD MANAGER ****\n")
        print("1. Add password")
        print("2. View passwords")
        print("3. Search password")
        print("4. Update password")
        print("5. Delete password")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            Add_password(cursor, conn)

        elif choice == "2":
            View_password(cursor)

        elif choice == "3":
            Search_password(cursor)

        elif choice == "4":
            Update_password(cursor, conn)

        elif choice == "5":
            Delete_password(cursor, conn)

        elif choice == "6":
            print("Thank you for using the password manager")
            break

        else:
            print("Invalid choice!")


Main(cursor, conn)
# Closing the connection
conn.close()
