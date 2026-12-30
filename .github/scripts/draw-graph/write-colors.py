import json
import os

def theme(text, muted, colors):
    side = {"width": 32, "bitmap": ["0"] * 16}
    return {
        "type": "bitmap", "growingAnimation": True, "backgroundColor": "transparent",
        "foregroundColor": text, "strongColor": text, "weakColor": muted, "radarColor": muted,
        "contribPatterns": [
            {"top": {"width": 32, "bitmap": ["0"] * 32, "backgroundColor": color, "foregroundColor": color}, "left": side, "right": side}
            for color in colors
        ],
    }
light = theme("#1f2328", "#59636e", ["#eef0f3", "#12936a", "#2a56d6", "#d79c33", "#c0173a"])
light["darkMode"] = theme("#f0f6fc", "#9198a1", ["#262d38", "#17a478", "#4a73f2", "#dfa94a", "#d82a4c"])
light["fileName"] = "gitblock.svg"
with open(os.environ["RUNNER_TEMP"] + "/graph-settings.json", "w") as file:
    json.dump(light, file)
