import React from 'react';

interface DashboardCardProps {
  title: string;
  icon: React.ReactNode;
  children: React.ReactNode;
  badge?: string;
  badgeType?: 'success' | 'warning' | 'error' | 'info' | 'neutral';
  className?: string;
}

export const DashboardCard: React.FC<DashboardCardProps> = ({
  title,
  icon,
  children,
  badge,
  badgeType = 'neutral',
  className = '',
}) => {
  return (
    <div className={`dashboard-card ${className}`}>
      <div className="card-header">
        <div className="card-title-group">
          <div className="card-icon">{icon}</div>
          <h3 className="card-title">{title}</h3>
        </div>
        {badge && <span className={`card-badge badge-${badgeType}`}>{badge}</span>}
      </div>
      <div className="card-content">{children}</div>
    </div>
  );
};
