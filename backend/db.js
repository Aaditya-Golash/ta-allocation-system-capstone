const mysql = require('mysql2');
require('dotenv').config();

const MAX_RETRIES = 10;
const RETRY_DELAY_MS = 3000;

function connectWithRetry(attempt = 1) {
    const connection = mysql.createConnection({
        host: process.env.DB_HOST || 'localhost',
        user: process.env.DB_USER || 'root',
        password: process.env.DB_PASSWORD || '',
        database: process.env.DB_NAME || 'yourdb',
        port: process.env.DB_PORT || 3306,
    });

    connection.connect((err) => {
        if (err) {
            console.error(`MySQL connection attempt ${attempt} failed:`, err.message);
            if (attempt < MAX_RETRIES) {
                console.log(`Retrying in ${RETRY_DELAY_MS / 1000}s...`);
                setTimeout(() => connectWithRetry(attempt + 1), RETRY_DELAY_MS);
            } else {
                console.error("Maximum retries reached. Exiting.");
                process.exit(1);
            }
        } else {
            console.log("Connected to MySQL");
            module.exports = connection;
        }
    });
}

connectWithRetry();