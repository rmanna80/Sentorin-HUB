"""Joins a few clips per product into the tour shown at the top of each product page and on the home page.

    python tools/record/make_tours.py            # every product, or name one: make_tours.py guard

Writes assets/media/<product>/tour.mp4, a poster tour.jpg and tour.json (chapter start times and
captions). build.py reads tour.json, so rebuild the site afterwards: python tools/site/build.py
"""
import os
import sys

from cast import tour

MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "media")

TOURS = {
    "scheduler": [("home", "Shift home: who's on, what's next"), ("calendar", "Calendar and swaps"),
                  ("overtime", "Overtime, offered fairly"), ("tasks", "Activity sheets and tasks"),
                  ("schedule", "Officer view: my schedule"), ("offline", "Works with no signal, syncs later")],
    "detail": [("route", "Draw the parade route"), ("area", "Outline the event area"), ("posts", "Add posts and hotspots"),
               ("calculate", "Calculate the staffing"), ("keep", "Keep a post, recalculate"),
               ("approve", "Approve and send to Scheduler")],
    "security": [("scan", "Run a scan"), ("overview", "Score and posture"), ("findings", "Findings in plain language"),
                 ("threats", "Threat detection"), ("behavior", "Behavior chains with evidence"),
                 ("assistant", "Offline explanations")],
    "nexus": [("overview", "Where the case stands"), ("conflicts", "Statements that disagree"),
              ("findings", "Straight to the source"), ("graph", "What connects"),
              ("theory", "Two theories, same evidence"), ("ask", "Ask the case")],
    "guard": [("block", "Stopped before it sends"), ("takeout", "Details taken out in one click"),
              ("warn", "A warning the officer can pass"), ("look", "What the supervisor sees"),
              ("rules", "The chief sets the rules"), ("month", "The monthly summary")],
}

if __name__ == "__main__":
    for product, clips in TOURS.items():
        if sys.argv[1:] and product not in sys.argv[1:]:
            continue
        d = os.path.join(MEDIA, product)
        length, chapters = tour([(os.path.join(d, f"{n}.mp4"), label) for n, label in clips],
                                os.path.join(d, "tour.mp4"), os.path.join(d, "tour.json"), crf=26)
        print(product, f"{length:.1f} s", len(chapters), "chapters")
