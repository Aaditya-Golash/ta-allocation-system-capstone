import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card";

export default function About() {
  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      <h1 className="text-3xl font-bold mb-8">About TA Application Portal</h1>
      
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Our Mission</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">
              The TA Application Portal streamlines the process of managing Teaching Assistant positions
              across the university. Our platform connects students, instructors, and administrators
              to create an efficient and transparent TA allocation system.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Key Features</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="list-disc list-inside space-y-2 text-gray-600">
              <li>Streamlined TA application process for students</li>
              <li>Efficient TA request management for instructors</li>
              <li>Centralized coordination for department administrators</li>
              <li>Comprehensive system management for administrators</li>
              <li>Transparent and fair allocation process</li>
            </ul>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>For Students</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">
              Apply for TA positions, track your applications, and manage your TA responsibilities
              all in one place. Our platform makes it easy to find and apply for positions that
              match your skills and interests.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>For Instructors</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">
              Submit TA requests, review applications, and provide feedback efficiently.
              Our system helps you find the best candidates for your courses and manage
              your teaching team effectively.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>For Coordinators</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">
              Oversee the entire TA allocation process, manage requests, and ensure fair
              distribution of TA positions across departments. Our tools help you make
              informed decisions and maintain system efficiency.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>For Administrators</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">
              Manage users, courses, and system settings. Control application windows
              and maintain the overall functionality of the platform. Our comprehensive
              admin tools give you full control over the system.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
} 