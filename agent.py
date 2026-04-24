import json
import os
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class ReflectionAgent:
    def __init__(self, tree_path):

        base_dir = os.path.dirname(os.path.abspath(__file__))
        full_path = os.path.join(base_dir, tree_path)

        with open(full_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.nodes = {n["id"]: n for n in data["nodes"]}

        self.state = {
            "axis1_internal": 0,
            "axis1_external": 0,

            "axis2_contribution": 0,
            "axis2_entitlement": 0,

            "axis3_self": 0,
            "axis3_other": 0,

            "answers": {}
        }

    # =========================================================
    # SIGNAL ENGINE
    # =========================================================
    def apply_signal(self, sig):
        if not sig:
            return

        sig = sig.lower()

        # Axis 1
        if any(x in sig for x in ["adapt", "control", "productive", "effort"]):
            self.state["axis1_internal"] += 1
        elif any(x in sig for x in ["luck", "others", "external", "pressure", "tough"]):
            self.state["axis1_external"] += 1

        # Axis 2
        if any(x in sig for x in ["help", "support", "beyond", "went"]):
            self.state["axis2_contribution"] += 1
        elif any(x in sig for x in ["unrecognized", "fair", "ignored"]):
            self.state["axis2_entitlement"] += 1

        # Axis 3
        if any(x in sig for x in ["customer", "team", "colleague", "others"]):
            self.state["axis3_other"] += 1
        elif any(x in sig for x in ["me", "myself", "just"]):
            self.state["axis3_self"] += 1

    # =========================================================
    # RUN TREE
    # =========================================================
    def run(self):

        current = "START"

        while current:
            node = self.nodes[current]
            ntype = node["type"]

            print("\n" + "=" * 60)
            print(node["text"])

            if ntype in ["start", "bridge", "reflection"]:
                current = node.get("next")
                continue

            if ntype == "end":
                break

            options = node["options"]

            for i, opt in enumerate(options):
                print(f"{i + 1}. {opt}")

            choice = input("Select option: ").strip()

            try:
                selected = options[int(choice) - 1]
            except:
                selected = options[0]

            self.state["answers"][current] = selected

            sig = node.get("signal", {}).get(selected, selected)
            self.apply_signal(sig)

            current = node.get("next")

        self.summary()

    # =========================================================
    # FINAL SUMMARY (CORRECT DT LOGIC)
    # =========================================================
    def summary(self):

        print("\n" + "=" * 60)
        print("FINAL REFLECTION SUMMARY")

        i1 = self.state["axis1_internal"]
        e1 = self.state["axis1_external"]

        c2 = self.state["axis2_contribution"]
        t2 = self.state["axis2_entitlement"]

        o3 = self.state["axis3_other"]
        s3 = self.state["axis3_self"]

        total = i1 + e1 + c2 + t2 + o3 + s3

        # =========================================================
        # STRICT CONFIDENCE MODEL
        # =========================================================
        if total == 0:
            confidence = "none"
        elif total == 1:
            confidence = "very low"
        elif total <= 3:
            confidence = "low"
        else:
            confidence = "medium"

        # =========================================================
        # SAFE AXIS DETECTION (NO FAKE INFERENCE)
        # =========================================================
        axis1 = "internal" if i1 > e1 else "external" if e1 > i1 else "insufficient"
        axis2 = "contribution" if c2 > t2 and (c2 + t2) > 0 else "insufficient"
        axis3 = "other-oriented" if o3 > s3 and (o3 + s3) > 0 else "insufficient"

        print(f"\nAxis 1: {axis1}")
        print(f"Axis 2: {axis2}")
        print(f"Axis 3: {axis3}")
        print(f"Confidence: {confidence}")

        # =========================================================
        # INSIGHT (SAFE + NON-FAKE)
        # =========================================================
        print("\nINSIGHT:")

        if confidence in ["none", "very low"]:

            print("- Insufficient data for behavioral analysis.")
            print("- Only minimal interaction recorded.")
            print("- No reliable psychological pattern can be inferred.")

        elif confidence == "low":

            signals = []

            if axis1 != "insufficient":
                signals.append(axis1 + " control tendency")

            if axis2 != "insufficient":
                signals.append(axis2 + " orientation hint")

            if axis3 != "insufficient":
                signals.append(axis3 + " perspective hint")

            if signals:
                print("- Early signals detected: " + ", ".join(signals))
            else:
                print("- Limited but inconclusive behavioral signals.")

        else:
            print("- Sufficient data for stable behavioral interpretation.")

        # =========================================================
        # ARCHETYPE (SAFE VERSION)
        # =========================================================
        print("\nPATTERN ANALYSIS:")

        if confidence in ["none", "very low"]:
            archetype = "Unclassified (insufficient data)"

        elif axis1 == "internal" and axis2 == "contribution" and axis3 == "other-oriented":
            archetype = "High-Agency Collaborative Driver"

        elif axis1 == "external":
            archetype = "External Attribution Profile"

        else:
            archetype = "Mixed / Emerging Profile"

        print(f"- {archetype} (confidence: {confidence})")

        # =========================================================
        # USER RESPONSE LOG
        # =========================================================
        print("\nYour responses:")
        for k, v in self.state["answers"].items():
            print(f"{k}: {v}")

        print("\nGood night 🌙")


# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    agent = ReflectionAgent("reflection-tree.json")
    agent.run()