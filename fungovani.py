from databaze import Databaze
from datetime import date


class Fungovani:
    SEARCH_KEYS = (
        "name", "type", "gender", "breed",
        "health_status", "description", "adoption_status",
        "vaccination_status"
    )

    ADOPTION_STATUSES = (
        "Waiting", "Waitlist", "In Progress", "Completed", "Rejected"
    )

    def __init__(self, on_login_success=None):
        self.db = Databaze()
        self.prihlaseny_uzivatel = None
        self.on_login_success = on_login_success
        self._dogs_cache = None

    # ZASE PASSWORDY

    def is_logged_in(self):
        return self.prihlaseny_uzivatel is not None

    @property
    def username(self):
        if self.prihlaseny_uzivatel is None:
            return None
        return self.prihlaseny_uzivatel["username"]

    @property
    def role(self):
        if self.prihlaseny_uzivatel is None:
            return None
        return self.prihlaseny_uzivatel.get("role") or "user"

    def is_admin(self):
        return self.is_logged_in() and self.role == "admin"

    def is_user(self):
        return self.is_logged_in() and self.role == "user"

    def is_viewer(self):
        return self.is_logged_in() and self.role == "viewer"

    def can_manage_animals(self):
        return self.is_admin()

    def can_apply_adoption(self):
        return self.is_user() or self.is_admin()

    def can_review_applications(self):
        return self.is_admin()

    def register(self, username, password, role="user"):
        # admin se neregistruje přes GUI
        if role == "admin":
            role = "user"
        return self.db.vytvor_ucet(username, password, role)

    def login(self, username, password):
        if not username.strip() or not password:
            return False, "Please fill in all fields."

        user = self.db.over_ucet(username, password)

        if user is None:
            return False, "Invalid username or password."

        self.prihlaseny_uzivatel = user

        if self.on_login_success:
            self.on_login_success(user["username"])

        return True, "Login successful!"

    def logout(self):
        self.prihlaseny_uzivatel = None

    def delete_account(self):
        if self.prihlaseny_uzivatel is None:
            return False, "No user is logged in."

        if self.role == "admin":
            return False, "Administrator account cannot be deleted."

        user_id = self.prihlaseny_uzivatel["id"]
        deleted = self.db.smaz_uzivatele(user_id)

        if deleted:
            self.prihlaseny_uzivatel = None
            return True, "Account deleted successfully."

        return False, "Could not delete the account."

    # ZVIRE

    def get_dogs(self, refresh=False):
        # Seznam se cachuje, DB se cte jen pri zmene nebo refresh=True
        if refresh or self._dogs_cache is None:
            self._dogs_cache = self.db.seznam_psu()
        return self._dogs_cache

    def get_breeds(self, animals=None):
        if animals is None:
            animals = self.get_dogs()
        return sorted({
            animal["breed"].strip()
            for animal in animals
            if animal.get("breed") and animal["breed"].strip()
        }, key=str.lower)

    def is_eligible_for_adoption(self, animal):
        """Healthy a není Under treatment; není Completed."""
        health = animal.get("health_status") or "Unknown"
        status = animal.get("adoption_status") or "Waiting"
        if health != "Healthy":
            return False
        if status == "Completed":
            return False
        return True

    def get_adoptable_dogs(self, refresh=False):
        dogs = self.get_dogs(refresh=refresh)
        return [d for d in dogs if self.is_eligible_for_adoption(d)]

    def add_dog(
        self,
        name,
        animal_type="Unknown",
        gender="Unknown",
        breed="",
        age=None,
        age_unit="Years",
        health_status="Unknown",
        description="",
        image_path=None,
        arrival_date=None,
        adoption_status="Waiting",
        vaccination_status="Not Vaccinated",
    ):
        if not self.can_manage_animals():
            raise PermissionError("Only administrator can add animals.")

        self._dogs_cache = None
        return self.db.pridej_psa(
            name, animal_type, gender, breed, age, age_unit,
            health_status, description, image_path,
            arrival_date, adoption_status, vaccination_status
        )

    def edit_dog(
        self,
        dog_id,
        name,
        animal_type="Unknown",
        gender="Unknown",
        breed="",
        age=None,
        age_unit="Years",
        health_status="Unknown",
        description="",
        image_path=None,
        arrival_date=None,
        adoption_status=None,
        vaccination_status=None,
    ):
        if not self.can_manage_animals():
            return False

        self._dogs_cache = None
        return self.db.uprav_psa(
            dog_id, name, animal_type, gender, breed, age, age_unit,
            health_status, description, image_path,
            arrival_date, adoption_status, vaccination_status
        )

    def delete_dog(self, dog_id):
        if not self.can_manage_animals():
            return False

        self._dogs_cache = None
        return self.db.smaz_psa(dog_id)

    def save_animal(
        self,
        dog_id,
        name,
        animal_type,
        gender,
        breed,
        age_text,
        age_unit,
        health_status,
        description,
        image_path,
        arrival_date=None,
        adoption_status=None,
        vaccination_status=None,
    ):
        """Validate and save an animal. dog_id None = add, else edit."""
        if not self.can_manage_animals():
            return False, "Only administrator can save animal profiles."

        name = name.strip()
        breed = breed.strip()
        age_text = (age_text or "").strip()
        description = (description or "").strip()

        if not name:
            return False, "Animal name is required."

        if age_text:
            try:
                age = int(age_text)
                if age < 0:
                    raise ValueError
            except ValueError:
                return False, "Age must be a non-negative whole number."
        else:
            age = None

        if not arrival_date:
            arrival_date = date.today().isoformat()

        try:
            if dog_id is not None:
                success = self.edit_dog(
                    dog_id, name, animal_type, gender, breed,
                    age, age_unit, health_status, description,
                    image_path, arrival_date, adoption_status,
                    vaccination_status
                )
                if not success:
                    return False, "Animal could not be updated."
                return True, "Animal profile updated successfully!"

            self.add_dog(
                name, animal_type, gender, breed,
                age, age_unit, health_status, description,
                image_path, arrival_date, adoption_status or "Waiting",
                vaccination_status or "Not Vaccinated"
            )
            return True, "Animal added successfully!"

        except Exception as err:
            return False, str(err)

    def submit_adoption_application(
        self, dog_id, first_name, last_name, email, phone, address, reason
    ):
        if not self.can_apply_adoption():
            return False, "You must be a registered user to apply for adoption."

        first_name = first_name.strip()
        last_name = last_name.strip()
        email = email.strip()
        phone = phone.strip()
        address = address.strip()
        reason = (reason or "").strip()

        if not all([first_name, last_name, email, phone, address]):
            return False, "Please fill in all required fields."

        dogs = {d["id"]: d for d in self.get_dogs(refresh=True)}
        dog = dogs.get(dog_id)
        if not dog:
            return False, "Animal not found."

        if not self.is_eligible_for_adoption(dog):
            return False, "This animal is not currently available for adoption."

        if dog.get("adoption_status") in ("Completed", "In Progress"):
            return False, "This animal is no longer accepting applications."

        user_id = self.prihlaseny_uzivatel["id"]
        self.db.pridej_zadost(
            dog_id, user_id, first_name, last_name,
            email, phone, address, reason
        )
        self._dogs_cache = None
        return True, "Adoption application submitted successfully!"

    def get_pending_applications(self):
        if not self.can_review_applications():
            return []
        return self.db.seznam_zadosti(pending_only=True)

    def get_all_applications(self):
        if not self.can_review_applications():
            return []
        return self.db.seznam_zadosti()

    def get_application(self, app_id):
        if not self.can_review_applications():
            return None
        return self.db.ziskej_zadost(app_id)

    def pending_count(self):
        if not self.can_review_applications():
            return 0
        return self.db.pocet_pending_zadosti()

    def approve_application(self, app_id, comment=""):
        if not self.can_review_applications():
            return False, "Only administrator can approve applications."
        ok = self.db.schval_zadost(app_id, comment)
        self._dogs_cache = None
        if ok:
            return True, "Application approved. Status set to In Progress."
        return False, "Could not approve application."

    def reject_application(self, app_id, comment=""):
        if not self.can_review_applications():
            return False, "Only administrator can reject applications."
        ok = self.db.zamitni_zadost(app_id, comment)
        self._dogs_cache = None
        if ok:
            return True, "Application rejected."
        return False, "Could not reject application."

    def complete_adoption(self, app_id, comment=""):
        if not self.can_review_applications():
            return False, "Only administrator can complete adoptions."
        ok = self.db.dokonci_adopci(app_id, comment)
        self._dogs_cache = None
        if ok:
            return True, "Adoption marked as Completed."
        return False, "Could not complete adoption (must be In Progress)."

    def get_statistics(self):
        return self.db.statistiky()

    # FILTRY A STRANKOVANI

    def filter_animals(
        self,
        animals,
        search="",
        animal_type="All",
        gender="All",
        breed="All",
        health="All",
        age_min="",
        age_max="",
        adoption_status="All",
    ):
        search = search.strip().lower()
        breed = breed.lower()

        age_min = age_min.strip()
        age_max = age_max.strip()
        minimum = int(age_min) if age_min.isdecimal() else None
        maximum = int(age_max) if age_max.isdecimal() else None

        result = []

        for animal in animals:
            if search and not any(
                search in str(animal.get(key) or "").lower()
                for key in self.SEARCH_KEYS
            ):
                continue

            if (animal_type != "All"
                    and (animal.get("type") or "Unknown") != animal_type):
                continue

            if (gender != "All"
                    and (animal.get("gender") or "Unknown") != gender):
                continue

            if (breed != "all"
                    and (animal.get("breed") or "").lower() != breed):
                continue

            if (health != "All"
                    and (animal.get("health_status") or "Unknown")
                    != health):
                continue

            if (adoption_status != "All"
                    and (animal.get("adoption_status") or "Waiting")
                    != adoption_status):
                continue

            if minimum is not None or maximum is not None:
                age = animal.get("age")
                if age is None:
                    continue
                if minimum is not None and age < minimum:
                    continue
                if maximum is not None and age > maximum:
                    continue

            result.append(animal)

        return result

    @staticmethod
    def paginate(animals, page, per_page):
        total_pages = max(1, -(-len(animals) // per_page))
        page = max(1, min(page, total_pages))
        start = (page - 1) * per_page
        return animals[start:start + per_page], page, total_pages, start

    @staticmethod
    def page_numbers(current, total):
        """Čísla stránek k zobrazení; None = tři tečky."""
        pages = sorted(
            p for p in {1, total, current - 1, current, current + 1}
            if 1 <= p <= total
        )
        result = []
        for p in pages:
            if result:
                gap = p - result[-1]
                if gap == 2:
                    result.append(result[-1] + 1)
                elif gap > 2:
                    result.append(None)
            result.append(p)
        return result

    @staticmethod
    def format_age(dog):
        if dog.get("age") is not None:
            return f"{dog['age']} {dog.get('age_unit') or 'Years'}"
        return "Unknown"