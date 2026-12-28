"""Run this after testing. It prints totals for your report, with no chat numbers."""
import store

store.setup()


def rate(rows):
    done = sum(r["answer"] == "done" for r in rows)
    return f"{done} of {len(rows)} tips marked Done" + (f" ({100 * done / len(rows):.0f}%)" if rows else "")


with store.connect() as db:
    people = db.execute("SELECT * FROM people").fetchall()
    tips = db.execute("SELECT * FROM tips").fetchall()

got = {t["person"] for t in tips}
acted = {t["person"] for t in tips if t["answer"] == "done"}
print("People who agreed to take part:", len(people))
print("People who got at least one tip:", len(got))
print("People who marked Done at least once:", len(acted))
print("\nAll tips:", rate(tips))
for kind in ("air", "window", "cooking", "night"):
    print(f"  {kind}:", rate([t for t in tips if t["kind"] == kind]))
for how, name in (("asked", "Asked for"), ("timed", "Sent on a timer")):
    print(f"{name}:", rate([t for t in tips if t["how"] == how]))
print("\nExperiment (cooking tip):")
for style in ("plain", "friendly"):
    rows = [t for t in tips if t["kind"] == "cooking" and t["style"] == style]
    print(f"  {style}, {len({r['person'] for r in rows})} people:", rate(rows))
print("\nBe honest in the report: Done is what people said, not proof. "
      "With 15-30 people, treat small differences as hints.")
