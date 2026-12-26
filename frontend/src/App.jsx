import { useEffect, useRef } from "react";
import gsap from "gsap";

import {
  ArrowDown,
  ArrowUpRight,
  Sparkles,
} from "lucide-react";

import CuisineShowcase from "./components/CuisineShowcase";
import GenieWorkspace from "./components/GenieWorkspace";
import PageTransition from "./components/PageTransition";

import "./App.css";

export default function App() {
  const heroRef = useRef(null);
  const imageRef = useRef(null);

  useEffect(() => {
    document.title = "Twiggy — Good food. No guesswork.";

    const hero = heroRef.current;
    const image = imageRef.current;

    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reducedMotion) return;

    const context = gsap.context(() => {
      gsap.from(".hero-line", {
        y: 100,
        opacity: 0,
        rotateX: -35,
        stagger: 0.15,
        duration: 1.2,
        ease: "power4.out",
      });

      gsap.from(
        [".hero-description", ".hero-actions"],
        {
          y: 30,
          opacity: 0,
          stagger: 0.15,
          duration: 0.8,
          delay: 0.6,
          ease: "power3.out",
        }
      );

      gsap.set(image, {
        scale: 1.06,
      });
    }, hero);

    const moveX = gsap.quickTo(image, "x", {
      duration: 0.8,
      ease: "power3.out",
    });

    const moveY = gsap.quickTo(image, "y", {
      duration: 0.8,
      ease: "power3.out",
    });

    function handlePointer(event) {
      const bounds = hero.getBoundingClientRect();

      const x =
        (event.clientX - bounds.left) / bounds.width - 0.5;

      const y =
        (event.clientY - bounds.top) / bounds.height - 0.5;

      moveX(x * 25);
      moveY(y * 20);
    }

    function resetPointer() {
      moveX(0);
      moveY(0);
    }

    hero.addEventListener("pointermove", handlePointer);
    hero.addEventListener("pointerleave", resetPointer);

    return () => {
      hero.removeEventListener(
        "pointermove",
        handlePointer
      );

      hero.removeEventListener(
        "pointerleave",
        resetPointer
      );

      gsap.killTweensOf(image);
      context.revert();
    };
  }, []);

  return (
    <div className="twiggy" id="home">

      <PageTransition />

      <header className="twiggy-nav">

        <a className="twiggy-logo" href="#home">
          twiggy<span>.</span>
        </a>

        <nav className="twiggy-nav-links">
          <a href="#food-explore">Explore</a>
          <a href="#genie">Genie</a>
        </nav>

        <a href="#genie" className="twiggy-order">
          Order now
          <ArrowUpRight size={16} />
        </a>

      </header>

      <main>

        <section className="hero" ref={heroRef}>

          <div
            className="hero-image"
            ref={imageRef}
          />

          <div className="hero-shade" />

          <div className="hero-content">

            <h1>
              <span className="hero-line">
                GOOD FOOD.
              </span>

              <span className="hero-line">
                NO GUESSWORK.
              </span>
            </h1>

            <p className="hero-description">
              Tell us what you're craving. Genie finds
              the right food for your taste, budget
              and preferences.
            </p>

            <div className="hero-actions">

              <a
                href="#genie"
                className="primary-button"
              >
                <Sparkles size={20} />
                Ask Genie
                <ArrowUpRight size={20} />
              </a>

              <a
                href="#food-explore"
                className="secondary-button"
              >
                Explore menu
                <ArrowDown size={18} />
              </a>

            </div>

          </div>

        </section>

        <section id="food-explore">

          <CuisineShowcase />

        </section>

        <GenieWorkspace />

      </main>

      <footer className="twiggy-footer">

        <a className="twiggy-logo" href="#home">
          twiggy<span>.</span>
        </a>

        <span>Food discovery, powered by AI.</span>

        <a href="#home">
          Back to top ↗
        </a>

      </footer>

    </div>
  );
}