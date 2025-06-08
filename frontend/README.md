# TA Application Portal Frontend

This is the frontend application for the Teaching Assistant (TA) Application Portal. It's built using React and modern web technologies to provide a seamless experience for students, instructors, coordinators, and administrators.

## 🚀 Features

- User authentication (Login/Register)
- Role-based access control
- Student portal for TA applications
- Instructor portal for TA requests
- Coordinator portal for TA assignments
- Admin portal for system management

## 🛠️ Tech Stack

- React (via Create React App)
- JavaScript
- Tailwind CSS for styling
- shadcn/ui for component library
- React Router for navigation
- Jest and React Testing Library for testing
- ESLint for linting

## 📦 Installation

1. Clone the repository
2. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
3. Install dependencies:
   ```bash
   npm install
   ```
4. Start the development server:
   ```bash
   npm start
   ```

## 🏗️ Project Structure

```
frontend/
├── public/
├── src/
│   ├── components/
│   │   └── ui/           # Reusable UI components
│   │   ├── pages/
│   │   │   ├── Home.js       # Landing page
│   │   │   ├── Login.js      # Login page
│   │   │   ├── Register.js   # Registration page
│   │   │   ├── student/      # Student portal pages
│   │   │   ├── instructor/   # Instructor portal pages
│   │   │   ├── coordinator/  # Coordinator portal pages
│   │   │   └── admin/        # Admin portal pages
│   │   ├── lib/             # Utility functions
│   │   ├── App.js           # Main application component
│   │   └── index.js         # Application entry point
```

## 🧪 Testing

Run the test suite:

```bash
npm test
```

## 📝 Code Style

This project uses ESLint for code linting. The configuration is based on the Create React App defaults with some additional rules.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
