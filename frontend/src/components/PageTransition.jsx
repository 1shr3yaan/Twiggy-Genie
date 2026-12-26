import { useEffect, useRef } from "react";
import gsap from "gsap";
import "./PageTransition.css";

export default function PageTransition() {
  const overlay = useRef(null);
  const lettering = useRef(null);
  const running = useRef(false);

  useEffect(() => {
    let timeline;

    function navigate(event) {
      const link = event.target.closest?.("a[href^='#']");

      if (!link || event.defaultPrevented) return;
      if (event.ctrlKey || event.metaKey || event.shiftKey) return;

      const hash = link.getAttribute("href");

      if (!hash || hash === "#") return;

      const target = document.getElementById(hash.slice(1));

      if (!target) return;

      if (
        window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ) {
        return;
      }

      event.preventDefault();

      if (running.current) return;

      running.current = true;

      timeline = gsap.timeline({
        onComplete: () => {
          running.current = false;
          gsap.set(overlay.current, {
            visibility: "hidden",
          });
        },
      });

      timeline
        .set(overlay.current, {
          visibility: "visible",
          scaleY: 0,
          transformOrigin: "bottom",
        })

        .set(lettering.current, {
          y: 100,
          opacity: 0,
          scale: 0.8,
          rotateX: -30,
        })

        .to(overlay.current, {
          scaleY: 1,
          duration: 0.5,
          ease: "power4.inOut",
        })

        .to(
          lettering.current,
          {
            y: 0,
            opacity: 1,
            scale: 1,
            rotateX: 0,
            duration: 0.5,
            ease: "power3.out",
          },
          "-=0.25"
        )

        .call(() => {
          target.scrollIntoView({
            behavior: "instant",
            block: "start",
          });

          if (window.location.hash !== hash) {
            window.history.pushState(null, "", hash);
          }
        })

        .to(lettering.current, {
          scale: 1.5,
          opacity: 0,
          y: -100,
          duration: 0.4,
          ease: "power3.in",
        })

        .set(overlay.current, {
          transformOrigin: "top",
        })

        .to(overlay.current, {
          scaleY: 0,
          duration: 0.6,
          ease: "power4.inOut",
        });
    }

    document.addEventListener("click", navigate);

    return () => {
      document.removeEventListener("click", navigate);
      timeline?.kill();
      running.current = false;
    };
  }, []);

  return (
    <div
      ref={overlay}
      className="page-transition"
      aria-hidden="true"
    >
      <div className="transition-ring ring-one" />
      <div className="transition-ring ring-two" />

      <span
        ref={lettering}
        className="transition-lettering"
      >
        TWIGGY.
      </span>
    </div>
  );
}