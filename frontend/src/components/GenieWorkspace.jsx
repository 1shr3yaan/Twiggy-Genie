import { useState } from "react";

import {
  ArrowUp,
  Sparkles,
  CheckCircle2,
  LoaderCircle,
  XCircle,
  LogOut,
} from "lucide-react";

import { apiRequest, streamChat } from "../services/api";

import CartPanel from "./CartPanel";
import OrderTracker from "./OrderTracker";

import "./GenieWorkspace.css";

const suggestions = [
  "Something spicy under ₹300",
  "Vegetarian food in 30 minutes",
  "Show me South Indian options",
  "Find me Jain-friendly food",
];

const cities = [
  "Bengaluru",
  "Mumbai",
  "Delhi",
  "Hyderabad",
  "Pune",
  "Chennai",
];

const initialProfile = {
  name: "",
  email: "",
  password: "",
  address: "",
  city: "Bengaluru",
  diet: "veg",
  allergens: "",
  budget: 500,
};

export default function GenieWorkspace() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);

  const [token, setToken] = useState("");
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");

  const [authMode, setAuthMode] = useState("login");
  const [authBusy, setAuthBusy] = useState(false);
  const [form, setForm] = useState(initialProfile);

  const [cart, setCart] = useState(null);
  const [order, setOrder] = useState(null);

  const [
    confirmationRequired,
    setConfirmationRequired,
  ] = useState(false);

  function updateForm(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function refreshCart(accessToken) {
    try {
      const result = await apiRequest(
        "/api/cart",
        "GET",
        undefined,
        accessToken
      );

      setCart(result);
    } catch (err) {
      console.warn("Cart refresh failed:", err.message);
    }
  }

  async function initializeSession(accessToken) {
    const user = await apiRequest(
      "/api/profile",
      "GET",
      undefined,
      accessToken
    );

    setMessages([]);
    setOrder(null);
    setCart(null);
    setConfirmationRequired(false);

    setProfile(user);
    setToken(accessToken);

    await refreshCart(accessToken);
  }

  async function authenticate(event) {
    event.preventDefault();

    setAuthBusy(true);
    setError("");

    try {
      const signup = authMode === "signup";

      const payload = signup
        ? {
            name: form.name,
            email: form.email,
            password: form.password,
            address: form.address,
            city: form.city,
            diet: form.diet,
            budget: Number(form.budget),
            allergens: form.allergens
              .split(",")
              .map((item) => item.trim().toLowerCase())
              .filter(Boolean),
          }
        : {
            email: form.email,
            password: form.password,
          };

      const response = await apiRequest(
        signup ? "/api/signup" : "/api/login",
        "POST",
        payload
      );

      await initializeSession(response.token);

      setForm(initialProfile);
    } catch (err) {
      setError(err.message);
    } finally {
      setAuthBusy(false);
    }
  }

  async function startDemo() {
    setError("");
    setAuthBusy(true);

    try {
      const result = await apiRequest(
        "/api/eval/token",
        "POST",
        {
          diet: "veg",
          allergens: ["peanut"],
          city: "Bengaluru",
          budget: 500,
        }
      );

      await initializeSession(result.token);
    } catch (err) {
      setError(err.message);
    } finally {
      setAuthBusy(false);
    }
  }

  function logout() {
    if (busy || authBusy) return;

    setToken("");
    setProfile(null);
    setMessages([]);
    setCart(null);
    setOrder(null);
    setConfirmationRequired(false);
    setInput("");
    setError("");
  }

  async function sendMessage(text) {
    const message = text.trim();

    if (!message || busy || !token) return;

    const assistantId = crypto.randomUUID();

    setMessages((previous) => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: "user",
        text: message,
      },
      {
        id: assistantId,
        role: "assistant",
        text: "",
        tools: [],
      },
    ]);

    setInput("");
    setBusy(true);
    setConfirmationRequired(false);
    setError("");

    function updateAssistant(update) {
      setMessages((previous) =>
        previous.map((item) =>
          item.id === assistantId
            ? update(item)
            : item
        )
      );
    }

    try {
      await streamChat(
        { message },
        token,
        (event) => {
          if (event.type === "tool_start") {
            updateAssistant((item) => ({
              ...item,
              tools: [
                ...item.tools,
                {
                  name: event.tool,
                  status: "running",
                },
              ],
            }));

            return;
          }

          if (event.type === "tool_end") {
            updateAssistant((item) => {
              const tools = [...item.tools];

              const index = tools.findLastIndex(
                (tool) =>
                  tool.name === event.tool &&
                  tool.status === "running"
              );

              if (index !== -1) {
                tools[index] = {
                  ...tools[index],
                  status: event.success
                    ? "success"
                    : "failed",
                };
              }

              return { ...item, tools };
            });

            return;
          }

          if (event.type === "error") {
            setError(
              event.message || "Something went wrong."
            );

            return;
          }

          const result =
            event.data || event.result || event;

          if (result.cart) {
            setCart(result.cart);
          }

          if (result.order) {
            setOrder(result.order);
          }

          if (
            typeof result.confirmation_required ===
            "boolean"
          ) {
            setConfirmationRequired(
              result.confirmation_required
            );
          }

          if (result.order?.status === "PLACED") {
            setCart(null);
            setConfirmationRequired(false);
          }

          const reply =
            result.reply ||
            result.response ||
            result.message ||
            result.text;

          if (typeof reply === "string") {
            updateAssistant((item) => ({
              ...item,
              text: reply,
            }));
          }
        }
      );
    } catch (err) {
      setError(err.message);

      updateAssistant((item) => ({
        ...item,
        text:
          item.text ||
          "I couldn't complete that request.",
      }));
    } finally {
      await refreshCart(token);
      setBusy(false);
    }
  }

  return (
    <section id="genie" className="genie-workspace">

      <header className="genie-header">

        <div className="genie-brand">
          <Sparkles size={24} />
          <h2>Genie.</h2>
        </div>

        {token && (
          <div className="genie-account">

            <span className="genie-connected">
              Connected
            </span>

            <span>
              {profile?.name || "Guest"} · {profile?.city}
            </span>

            <button
              type="button"
              onClick={logout}
              disabled={busy}
              aria-label="Log out"
            >
              <LogOut size={18} />
            </button>

          </div>
        )}

      </header>

      {!token ? (

        <div className="auth-panel">

          <h3>
            {authMode === "login"
              ? "Welcome back."
              : "Let's get to know you."}
          </h3>

          <form
            className="auth-form"
            onSubmit={authenticate}
          >

            {authMode === "signup" && (
              <input
                name="name"
                placeholder="Full name"
                value={form.name}
                onChange={updateForm}
                required
              />
            )}

            <input
              name="email"
              type="email"
              placeholder="Email address"
              value={form.email}
              onChange={updateForm}
              required
            />

            <input
              name="password"
              type="password"
              placeholder="Password"
              value={form.password}
              onChange={updateForm}
              required
            />

            {authMode === "signup" && (
              <>
                <input
                  name="address"
                  placeholder="Delivery address"
                  value={form.address}
                  onChange={updateForm}
                  required
                />

                <select
                  name="city"
                  value={form.city}
                  onChange={updateForm}
                  aria-label="Delivery city"
                >
                  {cities.map((city) => (
                    <option key={city} value={city}>
                      {city}
                    </option>
                  ))}
                </select>

                <select
                  name="diet"
                  value={form.diet}
                  onChange={updateForm}
                  aria-label="Dietary preference"
                >
                  <option value="veg">
                    Vegetarian
                  </option>

                  <option value="nonveg">
                    Non-vegetarian
                  </option>

                  <option value="jain">
                    Jain
                  </option>

                  <option value="eggetarian">
                    Eggetarian
                  </option>
                </select>

                <input
                  name="allergens"
                  placeholder="Allergens, e.g. peanut, dairy"
                  value={form.allergens}
                  onChange={updateForm}
                />

                <label htmlFor="genie-budget">
                  Default budget (₹)
                </label>

                <input
                  id="genie-budget"
                  name="budget"
                  type="number"
                  min="1"
                  value={form.budget}
                  onChange={updateForm}
                  required
                />
              </>
            )}

            <button
              type="submit"
              className="primary-button"
              disabled={authBusy}
            >
              {authBusy
                ? "Please wait..."
                : authMode === "login"
                  ? "Sign in"
                  : "Create account"}
            </button>

          </form>

          <button
            type="button"
            className="genie-demo"
            disabled={authBusy}
            onClick={() => {
              setError("");

              setAuthMode(
                authMode === "login"
                  ? "signup"
                  : "login"
              );
            }}
          >
            {authMode === "login"
              ? "Create an account"
              : "Already have an account? Sign in"}
          </button>

          {import.meta.env.DEV && (
            <button
              type="button"
              className="genie-demo"
              onClick={startDemo}
              disabled={authBusy}
            >
              Start test session
            </button>
          )}

          {error && (
            <p className="genie-error">{error}</p>
          )}

        </div>

      ) : (

        <>

          <div className="genie-layout">

            <div className="genie-main">

              {messages.length === 0 && (
                <div className="genie-welcome">

                  <Sparkles size={36} />

                  <h3>
                    What's your craving?
                  </h3>

                  <p>
                    Tell me what you're hungry for.
                  </p>

                  <div className="genie-suggestions">

                    {suggestions.map((suggestion) => (
                      <button
                        key={suggestion}
                        disabled={busy}
                        onClick={() =>
                          sendMessage(suggestion)
                        }
                      >
                        {suggestion}
                      </button>
                    ))}

                  </div>

                </div>
              )}

              <div className="genie-messages">

                {messages.map((message) => (
                  <article
                    key={message.id}
                    className={`genie-message ${message.role}`}
                  >

                    <span className="message-author">
                      {message.role === "user"
                        ? "You"
                        : "Genie"}
                    </span>

                    {message.tools?.map((tool, index) => (
                      <div
                        key={index}
                        className="genie-tool"
                      >

                        {tool.status === "running" ? (
                          <LoaderCircle
                            className="genie-spinner"
                            size={16}
                          />
                        ) : tool.status === "success" ? (
                          <CheckCircle2 size={16} />
                        ) : (
                          <XCircle size={16} />
                        )}

                        {tool.name.replaceAll("_", " ")}

                      </div>
                    ))}

                    {message.text && (
                      <p>{message.text}</p>
                    )}

                  </article>
                ))}

                {busy && (
                  <div className="genie-thinking">

                    <LoaderCircle
                      size={17}
                      className="genie-spinner"
                    />

                    Genie is thinking...

                  </div>
                )}

              </div>

              {error && (
                <p className="genie-error">{error}</p>
              )}

              <form
                className="genie-input"
                onSubmit={(event) => {
                  event.preventDefault();
                  sendMessage(input);
                }}
              >

                <input
                  value={input}
                  onChange={(event) =>
                    setInput(event.target.value)
                  }
                  placeholder="Tell Genie what you want..."
                  disabled={busy}
                />

                <button
                  type="submit"
                  aria-label="Send message"
                  disabled={busy || !input.trim()}
                >
                  <ArrowUp size={22} />
                </button>

              </form>

            </div>

            <CartPanel
              cart={cart}
              confirmationRequired={
                confirmationRequired
              }
              busy={busy}
              onConfirm={() => sendMessage("yes")}
              onCancel={() => sendMessage("no")}
              onReview={() => sendMessage("review cart")}
            />

          </div>

          {order && (
            <OrderTracker
              order={order}
              busy={busy}
              onTrack={() =>
                sendMessage("track my order")
              }
            />
          )}

        </>

      )}

    </section>
  );
}