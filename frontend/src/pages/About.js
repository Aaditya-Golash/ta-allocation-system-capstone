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

        <Card>
          <CardHeader>
            <CardTitle>Developer Team</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-6 text-gray-600">
              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Aaditya Golash </h3>
                <p>
                  I'm a 5th-year Computer Science major with a Management minor. I've done my Co-op in IT support roles at UBCO and have built a few full-stack projects in Python, SQL, and JavaScript. Outside of school, I like going to the gym, cooking, swimming, and spending time with friends.
                </p>
              </div>

              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Gabriel Matuoca </h3>
                <p>
                  I am a Computer Science student going into my 5th year, with a Data Science Minor. Outside of school I enjoy weightlifting and playing chess.
                </p>
              </div>

              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Jessica Goel </h3>
                <p>
                  I'm a 4th year Computer Science student with a strong interest in technology both inside and outside the classroom. In my free time, I enjoy playing and exploring different types of video games and sports. I'm eager to expand my knowledge of programming languages and continue building skills that will strengthen my resume and prepare me for a career in tech. I am also a part of a few dance clubs as well.
                </p>
              </div>

              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Joshua Ward </h3>
                <p>
                  I am a fourth year student in Computer Science with interests in a lot of other academic fields, such as earth sciences, anthropology, psychology, and history. I have attained a degree in psychology and have a half-finished degree in music. My other interests include outdoor activies, reading, video and tabletop gaming, and painting miniatures.
                </p>
              </div>

              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Joy Umejiego</h3>
                <p>
                  I'm a 4th-year Computer Science student with hopes of becoming a nurse someday in the future. Outside of coding, I enjoy cooking, playing games, and catching up with friends.
                </p>
              </div>

              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Sammie Scully </h3>
                <p>
                  I have just finished my 3rd year of my Compsci Degree with Economics Minor. I have 2 cats named Spooky and Salem who I love very much. Outside of school I like crafting and going outside.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
} 