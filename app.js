const API_URL = "http://localhost:8000";

const form = document.querySelector("#note-form");
const submitButton = form.querySelector("button");
const list = document.querySelector("#notes");
const statusLine = document.querySelector("#status");
const errorBox = document.querySelector("#error");

// One place for every request, so all failures get a readable message.
async function request(path, options) {
  let response;
  try {
    response = await fetch(API_URL + path, options);
  } catch {
    // fetch only rejects when no response arrives (server down, CORS, network).
    throw new Error(`Can't reach the API at ${API_URL}. Check that it is running and allows this page (CORS).`);
  }

  if (!response.ok) {
    throw new Error(`The API answered with error ${response.status} ${response.statusText}`.trim() + ".");
  }

  if (response.status === 204) return null;

  const body = await response.text();
  try {
    return body ? JSON.parse(body) : null;
  } catch {
    throw new Error("The API sent a reply that isn't valid JSON.");
  }
}

function showError(action, error) {
  errorBox.textContent = `${action} ${error.message}`;
  errorBox.hidden = false;
}

function clearError() {
  errorBox.hidden = true;
}

// textContent (never innerHTML) so note content can't inject HTML.
function createNoteItem(note) {
  const item = document.createElement("li");

  const title = document.createElement("h2");
  title.textContent = note.title;

  const text = document.createElement("p");
  text.textContent = note.text;

  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Delete";
  button.setAttribute("aria-label", `Delete note: ${note.title}`);
  button.addEventListener("click", () => deleteNote(note, button));

  item.append(title, button, text);
  return item;
}

async function loadNotes() {
  statusLine.textContent = "Loading notes…";
  try {
    const notes = await request("/notes");
    if (!Array.isArray(notes)) throw new Error("The API did not return a list of notes.");
    list.replaceChildren(...notes.map(createNoteItem));
    statusLine.textContent = notes.length ? "" : "No notes yet. Add your first one above.";
  } catch (error) {
    statusLine.textContent = "";
    showError("Couldn't load notes.", error);
  }
}

async function addNote(event) {
  event.preventDefault();
  clearError();
  submitButton.disabled = true;

  const note = {
    title: form.elements.title.value.trim(),
    text: form.elements.text.value.trim(),
  };

  try {
    if (!note.title || !note.text) throw new Error("Fill in both the title and the text.");
    await request("/notes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(note),
    });
    form.reset(); // only after success, so a failed note isn't lost
    await loadNotes();
  } catch (error) {
    showError("Couldn't add the note.", error);
  } finally {
    submitButton.disabled = false;
  }
}

async function deleteNote(note, button) {
  if (!confirm(`Delete "${note.title}"?`)) return;
  clearError();
  button.disabled = true;

  try {
    await request(`/notes/${encodeURIComponent(note.id)}`, { method: "DELETE" });
    await loadNotes();
  } catch (error) {
    button.disabled = false;
    showError("Couldn't delete the note.", error);
  }
}

form.addEventListener("submit", addNote);
loadNotes();
