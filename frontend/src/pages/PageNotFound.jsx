
import React from "react";
import { Link } from "react-router-dom";

export default function PageNotFound() {
  return (
    <div style={{
      display: "flex",
      flexDirection: "column",
      justifyContent: "center",
      alignItems: "center",
      height: "100vh",
      backgroundColor: "#f8f9fa",
      color: "#343a40",
      fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
      textAlign: "center",
      padding: "2rem"
    }}>
      <h1 style={{ fontSize: "4rem", marginBottom: "1rem" }}> ERROR 404</h1>
      <h2 style={{ marginBottom: "1rem" }}>Page Not Found</h2>
      <p style={{ maxWidth: "400px", marginBottom: "2rem" }}>
        Sorry, the page you're looking for doesn't exist. It may have been moved or removed.
      </p>
      <Link
        to="/"
        style={{
          padding: "0.75rem 1.5rem",
          backgroundColor: "#007bff",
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
{/*import React from "react";
import { Link } from "react-router-dom"; // Used to let users navigate back home

// This is the default 404 page shown when the user enters an unknown route.
export default function PageNotFound() {
  return (
    <div style={{ textAlign: "center", padding: "4rem" }}>
      <h1>404 - Page Not Found</h1>
      <p>The page you’re looking for doesn’t exist.</p>
      {/* Link is used to route back to home without a full page refresh 
      <Link to="/">Return to Home</Link>
    </div>
  );
}
*/}