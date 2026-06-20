import json

databaze = {
    "matches": {}
}

if str(input("Potvrdit (ano): ")) != "ano":
    exit()


with open("databaze.json", "w") as f:
    json.dump(databaze, f, indent = 2)
    print("Databaze byla vyicstena")
