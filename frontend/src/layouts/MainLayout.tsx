import React from 'react';

const MainLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <div className="flex flex-col md:flex-row min-h-[calc(100vh-4rem)]">
      {children}
    </div>
  );
};

export default MainLayout;
