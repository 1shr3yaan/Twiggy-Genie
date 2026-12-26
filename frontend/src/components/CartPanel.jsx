import { ShoppingBag, Clock } from "lucide-react";

export default function CartPanel({
  cart,
  confirmationRequired,
  busy,
  onConfirm,
  onCancel,
  onReview,
}) {
  const items = cart?.items || [];

  return (
    <aside className="genie-cart">

      <div className="cart-heading">
        <ShoppingBag size={22} />
        <h3>Your cart</h3>
      </div>

      {!cart ? (
        <div className="cart-empty">
          <ShoppingBag size={40} />
          <p>No cart preview yet.</p>
          <small>Ask Genie to review your cart.</small>
        </div>
      ) : (
        <>
          <div className="cart-items">
            {items.map((item, index) => (
              <div
                className="cart-item"
                key={item.dish_id || index}
              >
                <div>
                  <h4>
                    {item.dish_name ||
                      item.name ||
                      item.dish?.name ||
                      item.dish_id ||
                      "Dish"}
                  </h4>

                  <small>
                    Quantity: {item.quantity ?? 1}
                  </small>
                </div>

                {item.price != null && (
                  <span>₹{item.price}</span>
                )}
              </div>
            ))}
          </div>

          <div className="cart-summary">
            {cart.total != null && (
              <div className="cart-total">
                <span>Total</span>
                <strong>₹{cart.total}</strong>
              </div>
            )}

            {cart.eta_minutes != null && (
              <p className="cart-eta">
                <Clock size={16} />
                {cart.eta_minutes} minutes
              </p>
            )}
          </div>
        </>
      )}

      {confirmationRequired ? (
        <>
          <button
            className="confirm-order"
            onClick={onConfirm}
            disabled={busy}
          >
            Confirm order
          </button>

          <button
            className="cancel-order"
            onClick={onCancel}
            disabled={busy}
          >
            Not now
          </button>
        </>
      ) : (
        <button
          className="cancel-order"
          onClick={onReview}
          disabled={busy}
        >
          Review cart
        </button>
      )}

    </aside>
  );
}