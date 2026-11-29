import assert from "node:assert/strict";
import { test } from "node:test";
import { ApiError, assetUrl, errorMessage, GENERIC_MESSAGE } from "../lib/api.ts";
import { mapWorkspace, type Workspace } from "../app/admin/adapter.ts";

test("assetUrl memakai host API untuk path relatif dan URL localhost lama", () => {
  assert.equal(assetUrl(null), undefined);
  assert.equal(assetUrl("/uploads/a.png"), "http://localhost:8000/uploads/a.png");
  assert.equal(assetUrl("http://127.0.0.1:8000/uploads/b.png"), "http://localhost:8000/uploads/b.png");
  assert.equal(assetUrl("https://cdn.example.org/c.png"), "https://cdn.example.org/c.png");
  // Hanya /uploads dan /static yang ditulis ulang
  assert.equal(assetUrl("http://localhost:8000/api/x"), "http://localhost:8000/api/x");
});

test("mapWorkspace memetakan topik, tipe soal, dan status pendaftaran", () => {
  const data = {
    topics: [{ id: 1, code: "ASB", name: "Siaga Bencana" }],
    modules: [{ id: 10, topic_id: 1, level: 2, title: "L2", status: "PUBLISHED" }],
    lessons: [{ id: 100, module_id: 10 }],
    quizzes: [{ id: 7, module_id: 10 }],
    members: [],
    registrations: [
      { id: 5, display_name: "Sari Dewi", email: null, registration_status: "PENDING", created_at: "2026-01-01T00:00:00Z" },
    ],
    materials: [],
    questions: [
      { id: 3, quiz_id: 7, prompt: "Urutkan", question_type: "ORDERING", options: ["a", "b"], correct_index: 0 },
    ],
    archived_questions: [],
    admins: [],
  } as unknown as Workspace;
  const out = mapWorkspace(data);
  assert.equal(out.registrations[0].status, "menunggu");
  assert.equal(out.registrations[0].initials, "SD");
  assert.equal(out.questions[0].topic, "ASB");
  assert.equal(out.questions[0].type, "Urutkan");
  assert.equal(out.questions[0].level, "Level 2");
});

test("errorMessage menyembunyikan error runtime dari pengguna", (t) => {
  t.mock.method(console, "error", () => {});
  assert.equal(errorMessage(new ApiError("Password lama salah", 400)), "Password lama salah");
  assert.equal(errorMessage(new Error("Pilih kuis tujuan.")), "Pilih kuis tujuan.");
  assert.equal(errorMessage(new TypeError("Cannot read properties of undefined (reading 'id')")), GENERIC_MESSAGE);
  assert.equal(errorMessage(new SyntaxError("Unexpected token < in JSON")), GENERIC_MESSAGE);
  assert.equal(errorMessage("boom"), GENERIC_MESSAGE);
});
