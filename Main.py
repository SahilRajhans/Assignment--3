import os, random, datetime

logged_user = ''
logged = False
role = ''
user_file = "users.txt"
score_file = "scores.txt"

# ================= USER MANAGEMENT ====================

def register():
    print("\n--- Registration ---")

    # check if user already registered in the system
    username = input("Enter username: ").strip()
    if os.path.exists(user_file):
        with open(user_file, "r") as f:
            for line in f:
                u = line.strip().split(",")[0]
                if u == username:
                    print(" This username is already registered.")
                    return

    password = input("Enter password (min 6 chars): ").strip()
    if len(password) < 6:
        print(" Password must be at least 6 characters long.")
        return

    name = input("Enter full name: ").strip()
    email = input("Enter email: ").strip()
    if "@" not in email or "." not in email:
        print(" Invalid email format.")
        return

    branch = input("Enter branch: ").strip()
    year = input("Enter year (1-4): ").strip()
    if not year.isdigit() or not (1 <= int(year) <= 4):
        print(" Year must be between 1 and 4.")
        return

    contact = input("Enter 10-digit contact number: ").strip()
    if not (contact.isdigit() and len(contact) == 10):
        print(" Invalid contact number.")
        return

    user_role = input("Enter role (user/admin): ").strip().lower()
    if user_role not in ["user", "admin"]:
        print(" Role must be either 'user' or 'admin'.")
        return

    # store data in users.txt
    with open(user_file, "a") as f:
        f.write(f"{username},{password},{name},{email},{branch},{year},{contact},{user_role}\n")

    # create user-specific file
    with open(f"{username}.txt", "w") as uf:
        uf.write(f"Username: {username}\nName: {name}\nEmail: {email}\nBranch: {branch}\nYear: {year}\nContact: {contact}\nRole: {user_role}\n\nQuiz History:\n")

    print(f" Registration successful! A new file '{username}.txt' has been created for your data.")


def login():
    global logged_user, logged, role
    print("\n--- Login ---")

    if not os.path.exists(user_file) or os.stat(user_file).st_size == 0:
        print(" No registered users yet. Please register first.")
        return

    username = input("Enter username: ").strip()
    password = input("Enter password: ").strip()

    with open(user_file, "r") as f:
        for line in f:
            u, p, n, e, b, y, c, r = line.strip().split(",")
            if u == username and p == password:
                logged_user = username
                logged = True
                role = r
                print(f" Login successful! Welcome, {logged_user} ({role.upper()})")
                return
    print(" Invalid username or password.")


def show_profile():
    if not logged:
        print(" Please login first.")
        return

    print("\n--- Profile ---")
    with open(user_file, "r") as f:
        for line in f:
            u, p, n, e, b, y, c, r = line.strip().split(",")
            if u == logged_user:
                print(f"Username: {u}\nName: {n}\nEmail: {e}\nBranch: {b}\nYear: {y}\nContact: {c}\nRole: {r}")
                return


def update_profile():
    if not logged:
        print(" Please login first.")
        return

    print("\n--- Update Profile ---")
    new_name = input("Enter new name: ").strip()
    new_email = input("Enter new email: ").strip()
    new_branch = input("Enter new branch: ").strip()
    new_year = input("Enter new year: ").strip()
    new_contact = input("Enter new contact: ").strip()

    users = []
    with open(user_file, "r") as f:
        for line in f:
            u, p, n, e, b, y, c, r = line.strip().split(",")
            if u == logged_user:
                users.append(f"{u},{p},{new_name},{new_email},{new_branch},{new_year},{new_contact},{r}\n")
            else:
                users.append(line)

    with open(user_file, "w") as f:
        f.writelines(users)

    # update user’s personal file
    with open(f"{logged_user}.txt", "r") as old:
        lines = old.readlines()

    with open(f"{logged_user}.txt", "w") as new:
        new.write(f"Username: {logged_user}\nName: {new_name}\nEmail: {new_email}\nBranch: {new_branch}\nYear: {new_year}\nContact: {new_contact}\nRole: {role}\n\nQuiz History:\n")
        # rewrite quiz history from old file
        for line in lines:
            if line.startswith("Quiz:"):
                new.write(line)
    print(" Profile updated successfully!")


def logout():
    global logged_user, logged, role
    if logged:
        print(f" {logged_user} logged out.")
        logged_user, logged, role = '', False, ''
    else:
        print(" No user is logged in.")


# ================= QUIZ SECTION ====================

def load_questions(category):
    filename = f"quiz_{category.lower()}.txt"
    if not os.path.exists(filename):
        print(f" No question file found for {category.upper()}")
        return []
    questions = []
    with open(filename, "r") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 6:
                q, o1, o2, o3, o4, ans = parts
                questions.append({
                    "question": q,
                    "options": [o1, o2, o3, o4],
                    "answer": int(ans)
                })
    return questions


def attempt_quiz():
    if not logged:
        print(" Please login first to attempt quiz.")
        return

    print("\n--- Quiz Categories ---")
    category = input("Choose category (DSA / DBMS / PYTHON): ").strip().lower()
    questions = load_questions(category)
    if not questions:
        return

    random.shuffle(questions)
    questions = questions[:5]
    score = 0
    total = len(questions)

    for i, q in enumerate(questions, start=1):
        print(f"\nQ{i}: {q['question']}")
        for j, opt in enumerate(q['options'], start=1):
            print(f"  {j}. {opt}")
        try:
            ans = int(input("Enter your choice (1-4): "))
            if ans == q['answer']:
                score += 1
        except:
            print("Invalid input. Moving to next question.")

    print(f"\n You scored {score}/{total}")
    save_score(logged_user, category, score, total)


def save_score(username, category, marks, total):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(score_file, "a") as f:
        f.write(f"{username},{category},{marks},{total},{now}\n")
    # also save in user’s personal file
    with open(f"{username}.txt", "a") as uf:
        uf.write(f"Quiz: {category.upper()} | Score: {marks}/{total} | Date: {now}\n")


# ================= MAIN MENU ====================

def terminate():
    print(" Exiting program...")
    exit()


def main():
    while True:
        print("\n=== LNCT QUIZ SYSTEM ===")
        print("1. Register\n2. Login\n3. Profile\n4. Update Profile\n5. Attempt Quiz\n6. Logout\n7. Exit")
        choice = input("Select option (1-7): ").strip()

        if choice == '1':
            register()
        elif choice == '2':
            login()
        elif choice == '3':
            show_profile()
        elif choice == '4':
            update_profile()
        elif choice == '5':
            attempt_quiz()
        elif choice == '6':
            logout()
        elif choice == '7':
            terminate()
        else:
            print(" Invalid choice.")


# Run program
main()


