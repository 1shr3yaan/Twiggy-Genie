import { useState } from "react";
import { ArrowUpRight, Sparkles } from "lucide-react";
import { apiRequest } from "../services/api";
import "./AuthPanel.css";

const cities = [
  "Bengaluru",
  "Mumbai",
  "Delhi",
  "Hyderabad",
  "Pune",
  "Chennai",
];

export default function AuthPanel({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    city: "Bengaluru",
    address: "",
    diet: "veg",
    allergens: "",
    budget: 500,
  });

  const isSignup = mode === "signup";

  function updateField(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const credentials = {
        email: form.email.trim(),
        password: form.password,
      };

      const payload = isSignup
        ? {
            ...credentials,
            name: form.name.trim(),
            city: form.city,
            address: form.address.trim(),
            diet: form.diet,
            budget: Number(form.budget),
            allergens: form.allergens
              .split(",")
              .map((item) => item.trim().toLowerCase())
              .filter(Boolean),
          }
        : credentials;

      let result = await apiRequest(
        isSignup ? "/api/signup" : "/api/login",
        "POST",
        payload
      );

      if (isSignup && !result.token) {
        result = await apiRequest(
          "/api/login",
          "POST",
          credentials
        );
      }

      if (!result.token) {
        throw new Error("Authentication token missing.");
      }

      await onAuthenticated(result.token);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-layout">

      <div className="auth-intro">
        <Sparkles size={40} />

        <h2>
          YOUR FOOD.
          <br />
          YOUR RULES.
        </h2>

        <p>
          Genie remembers your preferences so your next
          meal is easier to find.
        </p>
      </div>

      <div className="auth-panel">

        <div className="auth-tabs">

          <button
            type="button"
            className={!isSignup ? "active" : ""}
            onClick={() => {
              setMode("login");
              setError("");
            }}
          >
            Log in
          </button>

          <button
            type="button"
            className={isSignup ? "active" : ""}
            onClick={() => {
              setMode("signup");
              setError("");
            }}
          >
            Sign up
          </button>

        </div>

        <h3>
          {isSignup
            ? "Create your account."
            : "Welcome back."}
        </h3>

        <form
          className="auth-form"
          onSubmit={handleSubmit}
        >

          {isSignup && (
            <label>
              Full name
              <input
                name="name"
                value={form.name}
                onChange={updateField}
                autoComplete="name"
                required
              />
            </label>
          )}

          <label>
            Email address
            <input
              name="email"
              type="email"
              value={form.email}
              onChange={updateField}
              autoComplete="email"
              required
            />
          </label>

          <label>
            Password
            <input
              name="password"
              type="password"
              value={form.password}
              onChange={updateField}
              autoComplete={
                isSignup
                  ? "new-password"
                  : "current-password"
              }
              minLength={isSignup ? 8 : undefined}
              required
            />
          </label>

          {isSignup && (
            <>

              <label>
                Delivery city
                <select
                  name="city"
                  value={form.city}
                  onChange={updateField}
                >
                  {cities.map((city) => (
                    <option key={city} value={city}>
                      {city}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Delivery address
                <textarea
                  name="address"
                  value={form.address}
                  onChange={updateField}
                  autoComplete="street-address"
                  required
                />
              </label>

              <label>
                Dietary preference
                <select
                  name="diet"
                  value={form.diet}
                  onChange={updateField}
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
              </label>

              <label>
                Food allergens
                <input
                  name="allergens"
                  placeholder="Peanuts, dairy, gluten..."
                  value={form.allergens}
                  onChange={updateField}
                />

                <small>
                  Separate each allergen with a comma.
                </small>
              </label>

              <label>
                Default budget (₹)
                <input
                  name="budget"
                  type="number"
                  min="1"
                  value={form.budget}
                  onChange={updateField}
                  required
                />
              </label>

            </>
          )}

          {error && (
            <p className="auth-error">{error}</p>
          )}

          <button
            type="submit"
            className="auth-submit"
            disabled={loading}
          >
            {loading
              ? "Please wait..."
              : isSignup
                ? "Create account"
                : "Log in"}

            <ArrowUpRight size={20} />
          </button>

        </form>
      </div>
    </div>
  );
}