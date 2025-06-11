import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom"; // Import routing system
import PageNotFound from "./pages/PageNotFound"; // Our custom 404 page
import "./App.css"; // App-wide styles

function App() {
  return (
    // Router wraps our whole app and enables navigation between pages
    <Router>
      <Routes>
        {/* This is the default home route (landing page) */}
        <Route path="/" element={
          <div className="App">
            <header className="App-header">
              <h1>Welcome to the TA Management System</h1>
              <p>Edit <code>App.js</code> to customize this landing page.</p>
            </header>
          </div>
        } />

        {/* This wildcard route catches all unknown URLs and shows the 404 page */}
        <Route path="*" element={<PageNotFound />} />
      </Routes> 
    </Router>
  );
}

export default App;
