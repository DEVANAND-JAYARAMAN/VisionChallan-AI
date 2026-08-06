import React from 'react';

interface NavbarProps {
  theme: 'light' | 'dark';
  toggleTheme: () => void;
}

const Navbar: React.FC<NavbarProps> = ({ theme, toggleTheme }) => {
  return (
    <nav className="topbar">
      <div className="topbar__brand">
        <span className="topbar__mark" />
        <span className="topbar__title">VisionChallan AI</span>
      </div>

      <div className="topbar__actions">
        <div className="topbar__status">
          <span className="topbar__status-dot" />
          <span>Backend connected</span>
        </div>

        <button
          onClick={toggleTheme}
          className="topbar__toggle"
          aria-label="Toggle theme"
        >
          {theme === 'dark' ? 'Light' : 'Dark'} mode
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
