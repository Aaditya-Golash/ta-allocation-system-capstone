// src/App.js
import React from 'react';
import logo from './logo.svg';
import './App.css';

function App() {
    return (
        <div className="App">
            <header className="App-header">
                {/* Your existing logo and text */}
                <img src={logo} className="App-logo" alt="logo" />
                <p>
                    Edit <code>src/App.js</code> and save to reload.
                </p>
                <a
                    className="App-link"
                    href="https://reactjs.org"
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    Learn React
                </a>

                {/* <— Add your CSS Test link here */}
                <p style={{ marginTop: '1.5rem' }}>
                    <a
                        className="App-link"
                        href="/commonTest.html"
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        View common.css Test Page
                    </a>
                </p>
            </header>
        </div>
    );
}

export default App;