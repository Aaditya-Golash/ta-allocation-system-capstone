import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";

export default function FAQ() {
  const faqs = [
    {
      category: "For Students",
      questions: [
        {
          q: "How do I apply for a TA position?",
          a: "Log in to your student account, navigate to 'Available Positions', and click 'Apply' on any position you're interested in. Fill out the application form and submit."
        },
        {
          q: "Can I apply for multiple positions?",
          a: "Yes, you can apply for multiple positions, but you'll need to submit a separate application for each one."
        },
        {
          q: "How do I know if my application was accepted?",
          a: "You'll receive an email notification when your application status changes. You can also check the status in your 'My Applications' section."
        }
      ]
    },
    {
      category: "For Instructors",
      questions: [
        {
          q: "How do I request a TA for my course?",
          a: "Log in to your instructor account, go to 'TA Requests', and click 'New Request'. Fill out the required information about the position and submit."
        },
        {
          q: "How do I review applications?",
          a: "Go to the 'Applicants' section in your portal. You'll see all applications for your course and can review them there."
        },
        {
          q: "Can I provide feedback for TAs?",
          a: "Yes, you can provide feedback through the 'Feedback' section in your portal after the TA has completed their term."
        }
      ]
    },
    {
      category: "For Coordinators",
      questions: [
        {
          q: "How do I assign TAs to courses?",
          a: "Go to the 'Assign TAs' section, review the applications and requests, and use the assignment tools to match TAs with courses."
        },
        {
          q: "How do I manage TA requests?",
          a: "All TA requests can be managed through the 'Requests' section, where you can approve, modify, or reject requests."
        }
      ]
    },
    {
      category: "For Administrators",
      questions: [
        {
          q: "How do I manage application windows?",
          a: "Go to the 'Application Window' section in the admin portal to set start and end dates for TA applications."
        },
        {
          q: "How do I add new users to the system?",
          a: "Use the 'Manage Users' section to add new users, assign roles, and manage permissions."
        }
      ]
    }
  ];

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      <h1 className="text-3xl font-bold mb-8">Frequently Asked Questions</h1>
      
      <div className="space-y-8">
        {faqs.map((section, index) => (
          <Card key={index}>
            <CardHeader>
              <CardTitle>{section.category}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {section.questions.map((faq, faqIndex) => (
                  <div key={faqIndex} className="border-b last:border-b-0 pb-4 last:pb-0">
                    <h3 className="font-semibold text-lg mb-2">{faq.q}</h3>
                    <p className="text-gray-600">{faq.a}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
} 