const API_URL = (
  import.meta.env.VITE_API_URL || ""
).replace(/\/$/, "");

function headers(token) {
  return {
    "Content-Type": "application/json",
    ...(token
      ? { Authorization: `Bearer ${token}` }
      : {}),
  };
}

export async function apiRequest(
  path,
  method = "GET",
  body = null,
  token = null
) {
  const response = await fetch(`${API_URL}${path}`, {
    method,
    headers: headers(token),
    ...(body !== null
      ? { body: JSON.stringify(body) }
      : {}),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : data.error || "Request failed."
    );
  }

  return data;
}

export async function streamChat(payload, token, onEvent) {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: headers(token),
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Chat request failed (${response.status})`);
  }

  const contentType = response.headers.get("content-type") || "";

  if (contentType.includes("application/json")) {
    onEvent(await response.json());
    return;
  }

  if (!response.body) {
    throw new Error("Streaming is unavailable.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      const lines = buffer.split("\n");

      buffer = lines.pop() || "";

      for (const line of lines) {
        if (line.trim()) {
          onEvent(JSON.parse(line));
        }
      }
    }

    buffer += decoder.decode();

    if (buffer.trim()) {
      onEvent(JSON.parse(buffer));
    }
  } finally {
    reader.releaseLock();
  }
}