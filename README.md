# CareerLens

Double-click Start.cmd on Windows or run `python app.py` with Python 3.10 or newer.
No packages, API keys or internet connection required. If the browser does not open,
copy the local URL from the console. Keep the console open while using the app.
Press Ctrl+C in the console to stop.

Start with the example or click Clear. Click skill chips to add or remove skills.
Enter interests in English, then click Find career matches. Scroll the role cards
horizontally for more results. Choose a card to view its gaps and practice tasks.
Use Print / Save PDF to export the selected role. Refreshing resets the profile.

## How it works

app.py contains the role catalog, recommendation engine and local HTTP server.
index.html handles input, role selection and learning suggestions.
The content-based recommender computes TF-IDF vectors from the 12 role titles,
descriptions and skill lists, then compares interest text using cosine similarity.
The score combines 70% required skill coverage and 30% interest similarity.
If only one component has usable input it receives full weight. Zero overlap
roles are omitted. Ties follow catalog order.

The catalog is illustrative. This model uses word overlap, ignores unfamiliar
words and does not assess proficiency, qualifications or job market demand.
A gap means a skill was not selected. A score is not a probability.
No profile is saved to disk by the server.

Run `python -m unittest -v` in this directory to test the engine and HTTP endpoints.
To expand the catalog, edit ROLES in app.py and add corresponding tips in index.html.
