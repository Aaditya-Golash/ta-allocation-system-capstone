import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";

export default function FAQ() {
  const faqs = [
    {
      category: "For Students",
      questions: [
        {
          q: "What are the requirements to become a TA?",
          a: "To become a TA, you must be a current UBC student with a minimum GPA of 2.7, have taken the course you want to TA for (or an equivalent), and received a minimum grade of B+ in that course. You must also be available for the course schedule and submit all required documents including your resume and transcripts."
        },
        {
          q: "How do I apply for a TA position?",
          a: "Log in to your student account, and click 'Apply' on any position you're interested in. Fill out the application form and submit."
        },
        {
          q: "Can I apply for multiple positions?",
          a: "Yes, you can apply for multiple TA positions. However, you'll need to submit a separate application for each course. Keep in mind that you can only be assigned to positions that don't have scheduling conflicts, and the total hours across all positions cannot exceed 12 hours per week."
        },
        {
          q: "How do I know if my application was accepted?",
          a: "You'll receive an email notification when your application status changes (pending, under review, accepted, or rejected). You can also check your application status anytime by logging in and viewing your 'Candidate Home' section where all your applications are listed."
        },
        {
          q: "What is the typical workload for a TA position?",
          a: "TA positions typically require 8-12 hours per week, including lab/tutorial sessions (2-3 hours), office hours (2-3 hours), grading assignments (3-5 hours), and preparation time. The exact breakdown depends on the specific course requirements."
        },
        {
          q: "How much do TAs get paid?",
          a: "TA compensation varies by department and course level. Undergraduate TAs typically receive $18-22 per hour, while graduate TAs may receive higher rates plus potential tuition benefits. Payment is usually processed bi-weekly through UBC's payroll system."
        },
        {
          q: "What happens if I need to miss a scheduled session?",
          a: "If you need to miss a lab, tutorial, or office hours, you must notify your course instructor and the TA Coordinator at least 48 hours in advance. For emergencies, contact them immediately. You may need to arrange for another TA to cover your session or make up the hours later."
        }
      ]
    },
    {
      category: "For Instructors",
      questions: [
        {
          q: "How do I request TAs for my course?",
          a: "Log in to your instructor account, go to your Dashboard to view your courses, and click 'Request TAs' for the relevant course. This will pre-fill course information. Specify the number of TAs needed, minimum requirements (GPA, grades, experience), and preferred qualifications. Submit your request for coordinator approval."
        },
        {
          q: "When should I submit my TA request?",
          a: "TA requests should be submitted at least 4-6 weeks before the start of the term to allow sufficient time for the application process, review, and assignment. Late requests may result in limited candidate pools or unfilled positions."
        },
        {
          q: "How do I review and select TA applicants?",
          a: "Once applications are received, go to the 'Applicants' section in your portal. You can view detailed applicant profiles including academic records, previous TA experience, availability, and cover letters. Use the filtering and sorting tools to find the best candidates, then approve or reject applications."
        },
        {
          q: "Can I request specific qualifications for my TAs?",
          a: "Yes, when submitting your TA request, you can specify minimum GPA requirements, required course grades, previous TA experience, academic level (undergraduate vs graduate), and preferred skills. However, be reasonable with requirements to ensure an adequate applicant pool."
        },
        {
          q: "How do I provide feedback for my TAs?",
          a: "At the end of the term, use the 'Feedback' section in your portal to evaluate your TAs. Rate them on criteria like reliability, communication, subject knowledge, and overall performance. This feedback is used for future TA assignments and helps maintain quality standards."
        },
        {
          q: "What if I'm not satisfied with an assigned TA?",
          a: "If you have concerns about a TA's performance, first try to address issues directly through feedback and guidance. If problems persist, contact the TA Coordinator immediately to discuss potential solutions, additional training, or reassignment if necessary."
        }
      ]
    },
    {
      category: "For TA Coordinators",
      questions: [
        {
          q: "How do I assign TAs to courses?",
          a: "Review TA requests from instructors and available applicant pools in the 'Dashboard' section. Use the 'Assign' feature to match qualified candidates with course requirements, considering factors like academic performance, availability, previous experience, and instructor preferences. Ensure fair distribution and avoid scheduling conflicts."
        },
        {
          q: "How do I manage the application timeline?",
          a: "Set clear application deadlines in the system, typically 2-3 weeks before the term starts. Monitor application volumes and send reminders to departments with low application rates. You can extend deadlines for courses with insufficient applicants if needed."
        },
        {
          q: "What should I do about courses with no applicants?",
          a: "For courses with no applicants, first check if the requirements are too restrictive. Contact the instructor to discuss adjusting requirements, increasing compensation, or splitting the position. You can also reach out to potential candidates directly or advertise the position more broadly."
        },
        {
          q: "How do I handle scheduling conflicts?",
          a: "Use the system's conflict detection tools to identify scheduling overlaps before making assignments. If conflicts arise, work with instructors to adjust lab times or split assignments among multiple TAs. Document all schedule changes and ensure affected parties are notified."
        },
        {
          q: "How do I track TA performance and feedback?",
          a: "Monitor instructor feedback through the 'Reviews' section and track TA ratings over time. Follow up on negative feedback and provide additional support or training as needed. Use performance data to inform future assignment decisions and identify exceptional TAs for recognition."
        }
      ]
    },
    {
      category: "For Administrators",
      questions: [
        {
          q: "How do I manage application periods?",
          a: "Use the 'Dashboard' section to set application windows for each term. Configure start and end dates for TA applications, ensuring adequate time for review and assignment. You can also set different deadlines for different departments if needed."
        },
        {
          q: "How do I add new users to the system?",
          a: "Access the 'Users' section to add new students, instructors, or coordinators. Assign appropriate roles and permissions based on their position. New users will receive email invitations with login instructions and initial setup requirements."
        },
        {
          q: "How do I manage courses and departments?",
          a: "Use the 'Courses' section to add new courses, update course information, and manage department structures. You can bulk import course data from university systems or add courses individually with details like enrollment caps, typical TA requirements, and scheduling information."
        },
        {
          q: "How do I generate reports and analytics?",
          a: "The system provides various reports including application statistics, assignment success rates, TA performance trends, and department-level analytics. Access these through the 'Reports' section and export data for further analysis or university reporting requirements."
        },
        {
          q: "How do I handle system issues or user support?",
          a: "Monitor system performance through the admin dashboard and address technical issues promptly. For user support, maintain documentation and FAQ resources. Escalate technical problems to IT support and communicate system maintenance or downtime to all users in advance."
        }
      ]
    },
    {
      category: "General System Information",
      questions: [
        {
          q: "What browsers are supported?",
          a: "The TA Allocation System works best with modern browsers including Chrome (recommended), Firefox, Safari, and Edge. Ensure your browser is updated to the latest version for optimal performance and security."
        },
        {
          q: "How do I reset my password?",
          a: "Click the 'Forgot Password' link on the login page and enter your UBC email address. You'll receive a password reset link via email. Follow the instructions to create a new password. If you don't receive the email, check your spam folder or contact support."
        },
        {
          q: "Is my personal information secure?",
          a: "Yes, the system uses industry-standard security measures including encrypted data transmission, secure password storage, and access controls. Personal information is only visible to authorized personnel and is used solely for TA assignment purposes."
        },
        {
          q: "Who do I contact for technical support?",
          a: "For technical issues, contact the TA Allocation System support team at ta-support@ubc.ca or use the 'Contact' form in the system. For urgent issues during peak periods (application deadlines, start of term), phone support is available at the number listed in your user portal."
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
              <CardTitle className="text-xl text-blue-700">{section.category}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                {section.questions.map((faq, faqIndex) => (
                  <div key={faqIndex} className="border-b last:border-b-0 pb-4 last:pb-0">
                    <h3 className="font-semibold text-lg mb-3 text-gray-800">{faq.q}</h3>
                    <p className="text-gray-600 leading-relaxed">{faq.a}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
      
      <div className="mt-12 p-6 bg-blue-50 rounded-lg">
        <h2 className="text-xl font-semibold mb-3 text-blue-800">Still have questions?</h2>
        <p className="text-blue-700 mb-4">
          If you can't find the answer you're looking for, please don't hesitate to reach out to us.
        </p>
        <div className="text-sm text-blue-600">
          <p><strong>Email:</strong> ta-support@ubc.ca</p>
          <p><strong>Phone:</strong> (604) 822-2211</p>
          <p><strong>Office Hours:</strong> Monday-Friday, 9:00 AM - 5:00 PM</p>
        </div>
      </div>
    </div>
  );
} 