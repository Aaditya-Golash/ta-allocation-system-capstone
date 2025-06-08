import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';

export default function IssueBoard() {

  const [issues] = useState({
    noApplicants: [
      {
        id: 1,
        course: 'COSC 210',
        section: '001',
        instructor: 'Dr. Smith',
        postedDate: '2024-03-01',
        requirements: ['COSC 210', 'Min Grade: A-', 'GPA: 3.0+']
      },
      {
        id: 2,
        course: 'MATH 200',
        section: '002',
        instructor: 'Dr. Johnson',
        postedDate: '2024-03-05',
        requirements: ['MATH 200', 'Min Grade: B+', 'GPA: 2.7+']
      }
    ],
    deniedApplications: [
      {
        id: 1,
        student: 'John Doe',
        studentId: '12345678',
        course: 'COSC 110',
        section: '001',
        instructor: 'Dr. Brown',
        reason: 'Declined position offer',
        date: '2024-03-10'
      },
      {
        id: 2,
        student: 'Jane Smith',
        studentId: '87654321',
        course: 'COSC 121',
        section: '002',
        instructor: 'Dr. Wilson',
        reason: 'Declined position offer',
        date: '2024-03-12'
      }
    ]
  });

  const handleContactInstructor = (course) => {
   
    alert(`Contacting instructor for ${course}`);
  };

  const handleContactStudent = (student) => {

    alert(`Contacting student ${student}`);
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold">Issue Board</h2>
        <Button variant="outline" onClick={() => window.print()}>Export Report</Button>
      </div>

      <Tabs defaultValue="no-applicants" className="space-y-4">
        <TabsList>
          <TabsTrigger value="no-applicants">
            No Applicants ({issues.noApplicants.length})
          </TabsTrigger>
          <TabsTrigger value="denied-applications">
            Denied Applications ({issues.deniedApplications.length})
          </TabsTrigger>
        </TabsList>

        <TabsContent value="no-applicants">
          <div className="grid gap-4">
            {issues.noApplicants.map((issue) => (
              <Card key={issue.id}>
                <CardHeader>
                  <CardTitle className="flex justify-between items-center">
                    <span>{issue.course} - Section {issue.section}</span>
                    <Button variant="outline" onClick={() => handleContactInstructor(issue.course)}>
                      Contact Instructor
                    </Button>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-gray-500">Instructor</p>
                      <p>{issue.instructor}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Posted Date</p>
                      <p>{issue.postedDate}</p>
                    </div>
                    <div className="col-span-2">
                      <p className="text-sm text-gray-500">Requirements</p>
                      <ul className="list-disc list-inside">
                        {issue.requirements.map((req, index) => (
                          <li key={index}>{req}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="denied-applications">
          <div className="grid gap-4">
            {issues.deniedApplications.map((issue) => (
              <Card key={issue.id}>
                <CardHeader>
                  <CardTitle className="flex justify-between items-center">
                    <span>{issue.course} - Section {issue.section}</span>
                    <Button variant="outline" onClick={() => handleContactStudent(issue.student)}>
                      Contact Student
                    </Button>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-gray-500">Student</p>
                      <p>{issue.student} ({issue.studentId})</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Date</p>
                      <p>{issue.date}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Instructor</p>
                      <p>{issue.instructor}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Reason</p>
                      <p>{issue.reason}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
} 