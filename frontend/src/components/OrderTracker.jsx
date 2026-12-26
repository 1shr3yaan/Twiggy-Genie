import {
  CheckCircle2,
  CookingPot,
  Bike,
  PackageCheck,
  ReceiptText,
  RefreshCw,
} from "lucide-react";

import "./OrderTracker.css";

const stages = [
  { status: "PLACED", label: "Order placed", icon: ReceiptText },
  { status: "ACCEPTED", label: "Accepted", icon: CheckCircle2 },
  { status: "PREPARING", label: "Preparing", icon: CookingPot },
  { status: "OUT_FOR_DELIVERY", label: "On the way", icon: Bike },
  { status: "DELIVERED", label: "Delivered", icon: PackageCheck },
];

export default function OrderTracker({
  order,
  onTrack,
  busy,
}) {
  if (!order) return null;

  const currentStage = stages.findIndex(
    (stage) => stage.status === order.status
  );

  const cancelled = [
    "CANCELLED",
    "CANCELED",
  ].includes(order.status);

  if (currentStage === -1 && !cancelled) {
    return null;
  }

  return (
    <section className="order-tracker">

      <div className="tracker-heading">
        <div>
          <span className="tracker-label">
            YOUR ORDER
          </span>

          <h2>
            {cancelled
              ? "Order cancelled."
              : order.status === "DELIVERED"
                ? "Food is here."
                : "It's happening."}
          </h2>
        </div>

        <button
          className="tracker-refresh"
          onClick={onTrack}
          disabled={busy}
          aria-label="Refresh order status"
        >
          <RefreshCw size={20} />
        </button>
      </div>

      <div className="tracker-id">
        ORDER ID · {order.order_id}
      </div>

      {!cancelled && (
        <>

          <div className="delivery-scene">

            <div className="delivery-orbit" />

            <Bike
              className="delivery-bike"
              size={100}
              strokeWidth={1.4}
            />

            <div className="delivery-shadow" />

          </div>

          <div className="tracker-progress">

            {stages.map((stage, index) => {
              const Icon = stage.icon;

              const state =
                index < currentStage
                  ? "completed"
                  : index === currentStage
                    ? "active"
                    : "pending";

              return (
                <div
                  key={stage.status}
                  className={`tracker-stage ${state}`}
                >
                  <div className="stage-icon">
                    <Icon size={22} />
                  </div>

                  <span>{stage.label}</span>
                </div>
              );
            })}

          </div>

        </>
      )}

      <div className="tracker-footer">

        <span>
          {order.status.replaceAll("_", " ")}
        </span>

        {typeof order.total === "number" && (
          <strong>₹{order.total}</strong>
        )}

      </div>

    </section>
  );
}