import React, { createContext, useContext, useState } from 'react';

const ScheduleContext = createContext(null);

export const ScheduleProvider = ({ children }) => {
  const [personalSchedule, setPersonalSchedule] = useState({
    Monday: [],
    Tuesday: [],
    Wednesday: [],
    Thursday: [],
    Friday: [],
    Saturday: [],
    Sunday: []
  });

  const [taSchedule, setTaSchedule] = useState({
    Monday: [],
    Tuesday: [],
    Wednesday: [],
    Thursday: [],
    Friday: [],
    Saturday: [],
    Sunday: []
  });

  const [acceptedAssignments, setAcceptedAssignments] = useState([]);


  const addPersonalScheduleItem = (day, scheduleItem) => {
    setPersonalSchedule(prev => ({
      ...prev,
      [day]: [...prev[day], scheduleItem]
    }));
  };


  const removePersonalScheduleItem = (day, itemIndex) => {
    setPersonalSchedule(prev => ({
      ...prev,
      [day]: prev[day].filter((_, index) => index !== itemIndex)
    }));
  };

  const importPersonalSchedule = (newSchedule) => {
    setPersonalSchedule(newSchedule);
  };

  const acceptTAAssignment = (assignment) => {

    setAcceptedAssignments(prev => [...prev, assignment]);

   
    if (assignment.type === 'TA') {

      const scheduleBlocks = [
        {
          startTime: '10:00 AM',
          endTime: '11:30 AM',
          title: `TA - ${assignment.course}`,
          location: 'Lab 201',
          type: 'lab',
          assignmentId: assignment.id
        }
      ];

      ['Tuesday', 'Thursday'].forEach(day => {
        setTaSchedule(prev => ({
          ...prev,
          [day]: [...prev[day], ...scheduleBlocks]
        }));
      });

      setTaSchedule(prev => ({
        ...prev,
        Wednesday: [...prev.Wednesday, {
          startTime: '2:00 PM',
          endTime: '4:00 PM',
          title: `TA - Office Hours`,
          location: 'Office 305',
          type: 'office_hours',
          assignmentId: assignment.id
        }]
      }));
    }
  };

  
  const removeTAAssignment = (assignmentId) => {
    setAcceptedAssignments(prev => prev.filter(a => a.id !== assignmentId));
    
    
    Object.keys(taSchedule).forEach(day => {
      setTaSchedule(prev => ({
        ...prev,
        [day]: prev[day].filter(item => item.assignmentId !== assignmentId)
      }));
    });
  };


  const bulkUpdatePersonalSchedule = (scheduleData) => {
    setPersonalSchedule(scheduleData);
  };

  
  const clearAllSchedules = () => {
    setPersonalSchedule({
      Monday: [], Tuesday: [], Wednesday: [], Thursday: [],
      Friday: [], Saturday: [], Sunday: []
    });
    setTaSchedule({
      Monday: [], Tuesday: [], Wednesday: [], Thursday: [],
      Friday: [], Saturday: [], Sunday: []
    });
    setAcceptedAssignments([]);
  };

  const value = {
    personalSchedule,
    taSchedule,
    acceptedAssignments,
    addPersonalScheduleItem,
    removePersonalScheduleItem,
    importPersonalSchedule,
    acceptTAAssignment,
    removeTAAssignment,
    bulkUpdatePersonalSchedule,
    clearAllSchedules
  };

  return (
    <ScheduleContext.Provider value={value}>
      {children}
    </ScheduleContext.Provider>
  );
};

export const useSchedule = () => {
  const context = useContext(ScheduleContext);
  if (!context) {
    throw new Error('useSchedule must be used within a ScheduleProvider');
  }
  return context;
}; 