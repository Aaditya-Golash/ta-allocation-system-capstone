// Standard React + React Router import
import React from "react";
import { Link } from "react-router-dom";

// Fallback component for unmatched routes (triggered by <Route path="*" />)
export default function PageNotFound() {
  return (
    <div
      style={{
        // Center content both vertically and horizontally using flexbox
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",

        // Take up full viewport height
        height: "100vh",

        // Light background + dark text for contrast
        backgroundColor: "#f8f9fa",
        color: "#343a40",

        // System-safe font stack for consistency
        fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",

        // Align inner text to center
        textAlign: "center",
        padding: "2rem"
      }}
    >
      {/* Large status code (semantic, for screen readers too) */}
      <h1 style={{ fontSize: "4rem", marginBottom: "1rem" }}>ERROR 404</h1>

      {/* Route-level error context */}
      <h2 style={{ marginBottom: "1rem" }}>Page Not Found</h2>

      {/* Short message for UX clarity */}
      <p style={{ maxWidth: "400px", marginBottom: "2rem" }}>
        Sorry, the page you're looking for doesn't exist. It may have been moved or removed.
      </p>

      {/* React Router <Link> avoids full-page reload (SPA behavior) */}
      <Link
        to="/"
        style={{
          padding: "0.75rem 1.5rem",         // Button styling
          backgroundColor: "#007bff",        // Bootstrap primary blue
          color: "#fff",
          textDecoration: "none",
          borderRadius: "0.25rem",
          fontWeight: "bold"
        }}
      >
        Return to Home
      </Link>
    </div>
  );
}
