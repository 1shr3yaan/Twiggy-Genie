import { useState } from "react";
import { ArrowLeft, ArrowRight } from "lucide-react";
import "./CuisineShowcase.css";

const cuisines = [
  {
    name: "Biryani",
    subtitle: "Layers of flavour.",
    description: "Fragrant rice, bold spices and slow-cooked goodness.",
    color: "#79361f",
    image: "/food/biryani.png",
  },
  {
    name: "South Indian",
    subtitle: "Crispy. Fresh. Familiar.",
    description: "From golden dosas to comforting southern classics.",
    color: "#4b5734",
    image: "/food/dosa.png",
  },
  {
    name: "Chinese",
    subtitle: "Turn up the heat.",
    description: "Wok-tossed favourites with punchy flavours.",
    color: "#742727",
    image: "/food/chinese.png",
  },
  {
    name: "Desserts",
    subtitle: "Save room for sweetness.",
    description: "Something sweet to end your meal.",
    color: "#583c59",
    image: "/food/dessert.png",
  },
];

export default function CuisineShowcase() {
  const [active, setActive] = useState(0);
  const cuisine = cuisines[active];

  function navigate(direction) {
    setActive(
      (current) =>
        (current + direction + cuisines.length) % cuisines.length
    );
  }

  return (
    <section
      id="experience"
      className="cuisine-showcase"
      style={{ backgroundColor: cuisine.color }}
    >
      <div className="cuisine-header">
        <span>EXPLORE THE MENU</span>

        <div className="cuisine-controls">
          <button
            aria-label="Previous cuisine"
            onClick={() => navigate(-1)}
          >
            <ArrowLeft size={20} />
          </button>

          <button
            aria-label="Next cuisine"
            onClick={() => navigate(1)}
          >
            <ArrowRight size={20} />
          </button>
        </div>
      </div>

      <div className="cuisine-stage" key={cuisine.name}>
        <h2 className="cuisine-background-title">
          {cuisine.name}
        </h2>

        <img
          className="cuisine-image"
          src={cuisine.image}
          alt=""
          onError={(event) => {
            event.currentTarget.style.display = "none";
          }}
        />

        <div className="cuisine-details">
          <h3>{cuisine.subtitle}</h3>
          <p>{cuisine.description}</p>
        </div>
      </div>

      <div className="cuisine-tabs">
        {cuisines.map((item, index) => (
          <button
            key={item.name}
            className={index === active ? "active" : ""}
            aria-pressed={index === active}
            onClick={() => setActive(index)}
          >
            {item.name}
          </button>
        ))}
      </div>
    </section>
  );
}