import json

databaze = {
    "matches": {}
}

with open("databaze.json", "w") as f:
    json.dump(databaze, f, indent = 2)
    print("Databaze byla vyicstena")
