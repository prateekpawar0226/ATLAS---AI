import React, { useState, useEffect } from 'react';
import { X, Sparkles, AlertCircle, Save } from 'lucide-react';
import { Employee, EmployeeCreateInput } from '../types';
import { createEmployee, updateEmployee } from '../services/api';

interface CreateEmployeeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (employee: Employee) => void;
  employeeToEdit?: Employee | null;
}

import { STARTER_EMPLOYEE_TEMPLATES } from '../constants/templates';

export const CreateEmployeeModal: React.FC<CreateEmployeeModalProps> = ({
  isOpen,
  onClose,
  onSuccess,
  employeeToEdit,
}) => {
  const [formData, setFormData] = useState<EmployeeCreateInput>({
    name: '',
    role: '',
    responsibilities: '',
    system_instructions: '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (employeeToEdit) {
      setFormData({
        name: employeeToEdit.name,
        role: employeeToEdit.role,
        responsibilities: employeeToEdit.responsibilities,
        system_instructions: employeeToEdit.system_instructions,
      });
    } else {
      setFormData({
        name: '',
        role: '',
        responsibilities: '',
        system_instructions: '',
      });
    }
    setError(null);
  }, [employeeToEdit, isOpen]);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.name.trim() || !formData.role.trim() || !formData.responsibilities.trim() || !formData.system_instructions.trim()) {
      setError('All fields are required and cannot be blank.');
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      let result: Employee;
      if (employeeToEdit) {
        result = await updateEmployee(employeeToEdit.id, formData);
      } else {
        result = await createEmployee(formData);
      }
      onSuccess(result);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to save employee.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const applyTemplate = (template: typeof STARTER_EMPLOYEE_TEMPLATES[0]) => {
    setFormData({
      name: template.name,
      role: template.role,
      responsibilities: template.responsibilities,
      system_instructions: template.system_instructions,
    });
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <Sparkles className="text-cyan" size={20} />
            <h3>{employeeToEdit ? 'Edit AI Employee' : 'Deploy New AI Employee'}</h3>
          </div>
          <button className="btn-icon" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        {!employeeToEdit && (
          <div className="template-strip">
            <span className="template-label">Quick Templates:</span>
            <div className="template-buttons">
              {STARTER_EMPLOYEE_TEMPLATES.map((t, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="btn-template"
                  onClick={() => applyTemplate(t)}
                >
                  {t.role}
                </button>
              ))}
            </div>
          </div>
        )}

        {error && (
          <div className="modal-error-banner">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="employee-form">
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="emp-name">Employee Name *</label>
              <input
                id="emp-name"
                type="text"
                className="form-input"
                placeholder="e.g. Atlas HR"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="emp-role">Professional Role *</label>
              <input
                id="emp-role"
                type="text"
                className="form-input"
                placeholder="e.g. HR Specialist"
                value={formData.role}
                onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="emp-resp">Core Responsibilities *</label>
            <textarea
              id="emp-resp"
              className="form-textarea"
              rows={3}
              placeholder="List the primary domain tasks and responsibilities..."
              value={formData.responsibilities}
              onChange={(e) => setFormData({ ...formData, responsibilities: e.target.value })}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="emp-instr">System Instructions & Boundaries *</label>
            <textarea
              id="emp-instr"
              className="form-textarea"
              rows={4}
              placeholder="Define behavioral persona, reasoning style, and explicit operational limits..."
              value={formData.system_instructions}
              onChange={(e) => setFormData({ ...formData, system_instructions: e.target.value })}
              required
            />
          </div>

          <div className="modal-actions">
            <button
              type="button"
              className="btn-secondary"
              onClick={onClose}
              disabled={isSubmitting}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
              disabled={isSubmitting}
            >
              <Save size={16} />
              <span>{isSubmitting ? 'Saving...' : employeeToEdit ? 'Save Changes' : 'Deploy Employee'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
