import React from "react";
import { Link } from "react-router-dom"; // Used to let users navigate back home

// This is the default 404 page shown when the user enters an unknown route.
export default function PageNotFound() {
  return (
    <div style={{ textAlign: "center", padding: "4rem" }}>
      <h1>404 - Page Not Found</h1>
      <p>The page you’re looking for doesn’t exist.</p>
      {/* Link is used to route back to home without a full page refresh */}
      <Link to="/">Return to Home</Link>
    </div>
  );
}
