import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
});

export async function uploadCsv(file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/upload-csv", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}

export async function analyzeCase(caseId) {
  const response = await api.post(`/analyze/${caseId}`);
  return response.data;
}

export async function explainCase(caseId) {
  const response = await api.post(`/explain/${caseId}`);
  return response.data;
}

export async function listCases() {
  const response = await api.get("/cases");
  return response.data;
}
