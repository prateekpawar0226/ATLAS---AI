import React, { useState } from 'react';
import {
  Users,
  Plus,
  Bot,
  Archive,
  Edit2,
  Clock,
  Search,
  Plug,
} from 'lucide-react';
import { Employee } from '../types';

interface EmployeeListProps {
  employees: Employee[];
  selectedEmployee: Employee | null;
  onSelectEmployee: (emp: Employee) => void;
  onOpenCreateModal: () => void;
  onOpenEditModal: (emp: Employee) => void;
  onOpenConnectorModal?: (emp: Employee) => void;
  onArchiveEmployee: (emp: Employee) => void;
  isLoading: boolean;
}

export const EmployeeList: React.FC<EmployeeListProps> = ({
  employees,
  selectedEmployee,
  onSelectEmployee,
  onOpenCreateModal,
  onOpenEditModal,
  onOpenConnectorModal,
  onArchiveEmployee,
  isLoading,
}) => {
  const [filter, setFilter] = useState<'all' | 'active' | 'archived'>('all');
  const [searchTerm, setSearchTerm] = useState('');

  const filteredEmployees = employees.filter((emp) => {
    const matchesFilter = filter === 'all' ? true : emp.status === filter;
    const matchesSearch =
      emp.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      emp.role.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  return (
    <div className="employee-sidebar">
      <div className="sidebar-header">
        <div className="sidebar-title-row">
          <div className="sidebar-title">
            <Users size={18} className="text-cyan" />
            <h3>AI Employees</h3>
            <span className="count-badge">{employees.length}</span>
          </div>
          <button
            id="deploy-employee-btn"
            className="btn-create-employee"
            onClick={onOpenCreateModal}
            title="Deploy New AI Employee"
          >
            <Plus size={16} />
            <span>New</span>
          </button>
        </div>

        {/* Search & Filter */}
        <div className="sidebar-filters">
          <div className="search-input-wrapper">
            <Search size={14} className="search-icon" />
            <input
              type="text"
              className="search-input"
              placeholder="Search employees..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>

          <div className="tab-filters">
            <button
              className={`tab-btn ${filter === 'all' ? 'active' : ''}`}
              onClick={() => setFilter('all')}
            >
              All
            </button>
            <button
              className={`tab-btn ${filter === 'active' ? 'active' : ''}`}
              onClick={() => setFilter('active')}
            >
              Active
            </button>
            <button
              className={`tab-btn ${filter === 'archived' ? 'active' : ''}`}
              onClick={() => setFilter('archived')}
            >
              Archived
            </button>
          </div>
        </div>
      </div>

      <div className="employee-cards-scroll">
        {isLoading ? (
          <div className="sidebar-loading">
            <Clock className="spin-animation text-cyan" size={20} />
            <span>Loading employees...</span>
          </div>
        ) : filteredEmployees.length === 0 ? (
          <div className="sidebar-empty">
            <Bot size={32} className="text-muted" />
            <p>No AI employees found</p>
            {filter !== 'all' || searchTerm ? (
              <button
                className="btn-link"
                onClick={() => {
                  setFilter('all');
                  setSearchTerm('');
                }}
              >
                Clear filters
              </button>
            ) : (
              <button className="btn-secondary btn-sm" onClick={onOpenCreateModal}>
                Deploy your first employee
              </button>
            )}
          </div>
        ) : (
          filteredEmployees.map((emp) => {
            const isSelected = selectedEmployee?.id === emp.id;
            const isActive = emp.status === 'active';

            return (
              <div
                key={emp.id}
                className={`employee-item-card ${isSelected ? 'selected' : ''} ${
                  !isActive ? 'archived' : ''
                }`}
                onClick={() => onSelectEmployee(emp)}
              >
                <div className="item-card-top">
                  <div className="item-identity">
                    <div className={`avatar-box ${isActive ? 'avatar-active' : 'avatar-archived'}`}>
                      <Bot size={18} />
                    </div>
                    <div>
                      <h4 className="employee-name">{emp.name}</h4>
                      <p className="employee-role">{emp.role}</p>
                    </div>
                  </div>

                  <span className={`status-tag status-${emp.status}`}>
                    {isActive ? 'Active' : 'Archived'}
                  </span>
                </div>

                <p className="employee-resp-preview">{emp.responsibilities}</p>

                <div className="item-card-footer">
                  <span className="updated-meta">
                    {new Date(emp.updated_at).toLocaleDateString()}
                  </span>

                  <div className="item-actions" onClick={(e) => e.stopPropagation()}>
                    {onOpenConnectorModal && isActive && (
                      <button
                        className="btn-icon-xs"
                        title="Configure connector permissions"
                        onClick={() => onOpenConnectorModal(emp)}
                      >
                        <Plug size={13} />
                      </button>
                    )}
                    <button
                      className="btn-icon-xs"
                      title="Edit employee instructions"
                      onClick={() => onOpenEditModal(emp)}
                    >
                      <Edit2 size={13} />
                    </button>
                    {isActive && (
                      <button
                        className="btn-icon-xs text-rose"
                        title="Archive employee"
                        onClick={() => onArchiveEmployee(emp)}
                      >
                        <Archive size={13} />
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};
