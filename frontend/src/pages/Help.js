import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";
import { Button } from "../components/ui/button";

export default function Help() {
  const helpSections = [
    {
      title: "Getting Started",
      content: [
        "Create an account or log in to your existing account",
        "Select your role (Student, Instructor, Coordinator, or Admin)",
        "Navigate to your dashboard to access role-specific features"
      ]
    },
    {
      title: "Student Guide",
      content: [
        "Browse available TA positions",
        "Submit applications for positions you're interested in",
        "Track your application status",
        "Update your profile and preferences"
      ]
    },
    {
      title: "Instructor Guide",
      content: [
        "Submit TA requests for your courses",
        "Review and evaluate applications",
        "Provide feedback for current TAs",
        "Manage your course's TA requirements"
      ]
    },
    {
      title: "Coordinator Guide",
      content: [
        "Review and manage TA requests",
        "Assign TAs to courses",
        "Monitor application statuses",
        "Ensure fair distribution of TA positions"
      ]
    },
    {
      title: "Admin Guide",
      content: [
        "Manage user accounts and permissions",
        "Configure system settings",
        "Control application windows",
        "Monitor system activity"
      ]
    }
  ];

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      <h1 className="text-3xl font-bold mb-8">Help & Documentation</h1>
      
      <div className="space-y-6">
        {helpSections.map((section, index) => (
          <Card key={index}>
            <CardHeader>
              <CardTitle>{section.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="list-disc list-inside space-y-2 text-gray-600">
                {section.content.map((item, itemIndex) => (
                  <li key={itemIndex}>{item}</li>
                ))}
              </ul>
            </CardContent>
          </Card>
        ))}

        <Card>
          <CardHeader>
            <CardTitle>Need Additional Help?</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-gray-600">
              If you need further assistance, please contact our support team:
            </p>
            <div className="space-y-2">
              <p className="text-gray-600">Email: support@ta-portal.edu</p>
              <p className="text-gray-600">Phone: (555) 123-4567</p>
              <p className="text-gray-600">Hours: Monday - Friday, 9:00 AM - 5:00 PM EST</p>
            </div>
            <Button onClick={() => window.location.href = '/contact'}>
              Contact Support
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
} 