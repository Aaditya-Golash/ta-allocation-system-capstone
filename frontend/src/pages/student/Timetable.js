import React from 'react';
import { useSchedule } from '../../context/ScheduleContext';

export default function Timetable() {
  const { personalSchedule, taSchedule, acceptedAssignments } = useSchedule();
  
  const timeSlots = [
    '8:00 AM', '8:30 AM', '9:00 AM', '9:30 AM', '10:00 AM', '10:30 AM',
    '11:00 AM', '11:30 AM', '12:00 PM', '12:30 PM', '1:00 PM', '1:30 PM',
    '2:00 PM', '2:30 PM', '3:00 PM', '3:30 PM', '4:00 PM', '4:30 PM',
    '5:00 PM', '5:30 PM', '6:00 PM', '6:30 PM'
  ];

  const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

  const getTimeSlotHeight = (startTime, endTime) => {
    const startIndex = timeSlots.indexOf(startTime);
    const endIndex = timeSlots.indexOf(endTime);
    if (startIndex === -1 || endIndex === -1) return 1;
    return endIndex - startIndex;
  };

  const getScheduleForTimeSlot = (day, timeSlot, scheduleType) => {
    const schedule = scheduleType === 'personal' ? personalSchedule[day] : taSchedule[day];
    if (!schedule) return null;
    
    return schedule.find(item => item.startTime === timeSlot);
  };

  const renderScheduleBlock = (item, type, height) => {
    const isPersonal = type === 'personal';
    const baseClasses = "absolute inset-x-1 text-xs font-medium text-white rounded shadow-sm overflow-hidden";
    const colorClasses = isPersonal 
      ? "bg-green-500 border-l-4 border-green-600" 
      : "bg-blue-600 border-l-4 border-blue-700";
    
    return (
      <div 
        className={`${baseClasses} ${colorClasses}`}
        style={{ height: `${height * 2.5}rem` }}
      >
        <div className="p-1">
          <div className="font-semibold text-xs leading-tight">{item.title}</div>
          <div className="text-xs opacity-90 leading-tight">{item.location}</div>
          <div className="text-xs opacity-75 leading-tight">
            {item.startTime} - {item.endTime}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <div className="flex items-center gap-4 mb-4">
          <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
            <span className="text-blue-600 font-bold text-lg">📅</span>
          </div>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Candidate's Timetable</h1>
            <p className="text-gray-600">Here you can see your school schedule as well as your accepted TA position's time blocks for the labs you will be teaching.</p>
            {acceptedAssignments.length > 0 && (
              <div className="mt-2 text-sm text-green-600 font-medium">
                ✓ {acceptedAssignments.length} TA assignment{acceptedAssignments.length !== 1 ? 's' : ''} accepted
              </div>
            )}
          </div>
        </div>
      </div>

      
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        <div className="overflow-x-auto">
          <div className="min-w-full">
            <table className="w-full border-collapse">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-2 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider w-20 border-r border-gray-200">
                    Time
                  </th>
                  {days.map(day => (
                    <th key={day} className="px-2 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider border-r border-gray-200 min-w-32">
                      {day}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white">
                {timeSlots.map((timeSlot, timeIndex) => (
                  <tr key={timeSlot} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="px-2 py-2 text-xs font-medium text-gray-900 bg-gray-50 border-r border-gray-200 sticky left-0">
                      {timeSlot}
                    </td>
                    {days.map(day => {
                      const personalItem = getScheduleForTimeSlot(day, timeSlot, 'personal');
                      const taItem = getScheduleForTimeSlot(day, timeSlot, 'ta');
                      
                      return (
                        <td key={`${day}-${timeSlot}`} className="px-1 py-1 text-center border-r border-gray-200 relative" style={{ height: '2.5rem' }}>
                          {personalItem && (
                            renderScheduleBlock(
                              personalItem, 
                              'personal', 
                              getTimeSlotHeight(personalItem.startTime, personalItem.endTime)
                            )
                          )}
                          {taItem && (
                            renderScheduleBlock(
                              taItem, 
                              'ta', 
                              getTimeSlotHeight(taItem.startTime, taItem.endTime)
                            )
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

   
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Legend</h3>
        <div className="flex flex-wrap gap-6">
          <div className="flex items-center gap-3">
            <div className="w-6 h-6 bg-green-500 border-l-4 border-green-600 rounded"></div>
            <span className="text-sm font-medium text-gray-700">Personal Schedule</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-6 h-6 bg-blue-600 border-l-4 border-blue-700 rounded"></div>
            <span className="text-sm font-medium text-gray-700">TA Schedule</span>
          </div>
        </div>
      </div>

   
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 rounded"></div>
            Personal Classes
          </h3>
          <div className="space-y-3">
            {Object.entries(personalSchedule).map(([day, classes]) => 
              classes.length > 0 && (
                <div key={day}>
                  <h4 className="font-medium text-gray-800 text-sm">{day}</h4>
                  <div className="ml-4 space-y-1">
                    {classes.map((cls, index) => (
                      <div key={index} className="text-sm text-gray-600">
                        <span className="font-medium">{cls.title}</span> - {cls.startTime} to {cls.endTime}
                        <span className="text-gray-500 ml-2">({cls.location})</span>
                      </div>
                    ))}
                  </div>
                </div>
              )
            )}
          </div>
        </div>

      
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <div className="w-4 h-4 bg-blue-600 rounded"></div>
            TA Assignments
          </h3>
          <div className="space-y-3">
            {Object.entries(taSchedule).map(([day, assignments]) => 
              assignments.length > 0 && (
                <div key={day}>
                  <h4 className="font-medium text-gray-800 text-sm">{day}</h4>
                  <div className="ml-4 space-y-1">
                    {assignments.map((assignment, index) => (
                      <div key={index} className="text-sm text-gray-600">
                        <span className="font-medium">{assignment.title}</span> - {assignment.startTime} to {assignment.endTime}
                        <span className="text-gray-500 ml-2">({assignment.location})</span>
                      </div>
                    ))}
                  </div>
                </div>
              )
            )}
          </div>
        </div>
      </div>
    </div>
  );
} 