from pymongo import MongoClient
from bson.objectid import ObjectId

client = MongoClient("mongodb://localhost:27017/")

db = client["myDogs"]

print("Welcome to showroom of dogs!")

def print_commands():
    print("Commands:")
    print("\t1) List dogs")
    print("\t2) Add a dog")
    print("\t3) Edit a dog")
    print("\t4) Delete a dog")
    print("\t5) Manage breeds")
    print("\t6) Exit application")

def list_dogs():
    dogs = db.dogs.find()
    for dog in dogs:
        print(f"{dog['_id']} - {dog['official_name']} ({dog['nick_name']}), Age:{dog['age']}, Breed id: {dog['breed']}")
    pass

def add_dog():
    print("Provide the dogs information")
    official_name = input("Official name: ")
    nick_name = input("Nick name: ")
    age = int(input("Age: "))
    weight = float(input("Weight (kg): "))
    height = float(input("Height (cm): "))
    breed = input("Breed ID: ")

    try:
        obreed_id = ObjectId(breed)
    except:
        print("Invalid Breed ID format.")
        return
        

    new_dog = {
        "official_name": official_name,
        "nick_name": nick_name,
        "age": age,
        "measurements": {
            "weight": weight,
            "height": height
        },
        "breed": obreed_id
    }

    db.dogs.insert_one(new_dog)
    
    print(f"Dog {nick_name} has been added!")



def edit_dog():
    print("Which dog do you want to edit?")
    dog_id = input("Dog ID: ")

    try:
        objid = ObjectId(dog_id)
    except:
        print("Invalid ID format.")
        return

    dog = db.dogs.find_one({"_id": objid})

    if not dog:
        print("No dog found with that ID.")
        return
    
    print("Provide new values or leave blank to keep current")

    new_official_name = input(f"Official name ({dog['official_name']}): ")
    new_nick_name = input(f"Nick name ({dog['nick_name']}): ")
    new_age = input(f"Age ({dog['age']}): ")
    new_weight = input(f"Weight kg ({dog['measurements']['weight']}): ")
    new_height = input(f"Height cm ({dog['measurements']['height']}): ")
    new_breed = input(f"Breed ID ({dog['breed']}): ")

    update_data = {}

    if new_official_name:
        update_data["official_name"] = new_official_name
    if new_nick_name:
        update_data["nick_name"] = new_nick_name
    if new_age:
        update_data["age"] = int(new_age)
    if new_weight:
        update_data["measurements.weight"] = float(new_weight)
    if new_height:
        update_data["measurements.height"] = float(new_height)
    if new_breed:
        try:
            update_data["breed"] = ObjectId(new_breed)
        except:
            print("Invalid Breed ID format. Breed not updated.")

    if update_data:
        db.dogs.update_one({"_id": objid}, {"$set": update_data})
        print("Dog updated successfully!")
    else:
        print("No changes made.")


def delete_dog():
    print("Which dog do you want to delete?")
    dog_id = input("Dog ID: ")

    try:
        objid = ObjectId(dog_id)
    except:
        print("Invalid ID format.")
        return

    dog = db.dogs.find_one({"_id": objid})
    if not dog:
        print("No dog found with that ID.")
        return
    
    print(f"Are you sure you want to delete {dog['official_name']} ({dog['nick_name']})?")
    confirm = input("Type Y to confirm: ")

    if confirm == "Y":
        db.dogs.delete_one({"_id": objid})
        print("Dog deleted successfully.")
    else:
        print("Delete cancelled.")
    pass

def manage_breeds():
    while True:
        print("Commands:")
        print("\t1) List breeds")
        print("\t2) Add a breed")
        print("\t3) Edit a breed")
        print("\t4) Delete a breed")
        print("\t5) Back to dogs")

        choice = input("Choose: ")

        if choice == "1":
            list_breeds()
        elif choice == "2":
            add_breed()
        elif choice == "3":
            edit_breed()
        elif choice == "4":
            delete_breed()
        elif choice == "5":
            break
        else:
            print("I don't know that command")

def list_breeds():
    breeds = db.breeds.find()
        
    for breed in breeds:
        usage_list = ", ".join(breed["usage"]) if "usage" in breed else "None"

        print(f"{breed['_id']} - {breed['breed']}\n"
            f"  Group: {breed['group']}\n"
            f"  Size: {breed['size']}\n"
            f"  Usage: {usage_list}\n")
    print()

def add_breed():
    print("Give information about the breed")

    breed_name = input("Breed name: ")
    group = int(input("Group number: "))
    usage_text = input('Usage (separate usages with comma ","): ')
    size = input("Size (small/medium/large): ").lower()

    usage = [u.strip() for u in usage_text.split(",")]

    new_breed = {
        "breed": breed_name,
        "group": group,
        "usage": usage,
        "size": size
    }

    db.breeds.insert_one(new_breed)
    print(f"Breed '{breed_name}' added!")

def edit_breed():
    print("Which breed do you want to edit?")
    breed_id = input("Breed ID: ")

    try:
        objid = ObjectId(breed_id)
    except:
        print("Invalid ID format.")
        return

    breed = db.breeds.find_one({"_id": objid})
    if not breed:
        print("No breed found with that ID.")
        return

    print("Provide new values or leave blank")

    new_name = input(f"Breed name ({breed['breed']}): ")
    new_group = input(f"Group ({breed['group']}): ")
    new_usage = input(f"Usage list ({', '.join(breed['usage'])}): ")
    new_size = input(f"Size ({breed['size']}): ")

    update_data = {}

    if new_name:
        update_data["breed"] = new_name
    if new_group:
        update_data["group"] = int(new_group)
    if new_usage:
        update_data["usage"] = [u.strip() for u in new_usage.split(",")]
    if new_size:
        update_data["size"] = new_size.lower()

    db.breeds.update_one({"_id": objid}, {"$set": update_data})

    print("Breed updated successfully!")

def delete_breed():
    print("Which breed do you want to delete?")
    breed_id = input("Breed ID: ")

    try:
        objid = ObjectId(breed_id)
    except:
        print("Invalid ID format.")
        return

    breed = db.breeds.find_one({"_id": objid})
    if not breed:
        print("No breed found with that ID.")
        return

    usage_count = db.dogs.count_documents({"breed": objid})

    if usage_count > 0:
        print(f"Can't delete! {usage_count} dogs are using this breed. Remove dogs first")
        return

    confirm = input(f"Type Y to delete '{breed['breed']}': ")

    if confirm == "Y":
        db.breeds.delete_one({"_id": objid})
        print("Breed deleted.")
    else:
        print("Delete cancelled.")


while True:
    print_commands()
    command = input("Type in the command number:")
    
    if command == "1":
        list_dogs()
    elif command == "2":
        add_dog()
    elif command == "3":
        edit_dog()
    elif command == "4":
        delete_dog()
    elif command == "5":
        manage_breeds()
    elif command == "6":
        break
    else:
        print("I don't know that command")

print("Goodbye!")