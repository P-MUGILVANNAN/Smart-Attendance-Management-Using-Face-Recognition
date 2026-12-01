import axios from 'axios';

const API_BASE_URL = '/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach Authorization Bearer token automatically
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 Unauthorized responses
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      const url = error.config?.url || '';
      // Only redirect on auth verification failure
      if (url.includes('/auth/me') && !window.location.pathname.includes('/login')) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user_role');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const triggerBlobDownload = (data: any, defaultFilename: string, mimeType: string) => {
  const blob = new Blob([data], { type: mimeType });
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', defaultFilename);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};

export const authService = {
  login: async (email: string, password: string) => {
    const res = await api.post('/auth/login', { email, password });
    return res.data;
  },
  logout: async () => {
    try {
      await api.post('/auth/logout');
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user_role');
    }
  },
  getCurrentUser: async () => {
    const res = await api.get('/auth/me');
    return res.data;
  },
};

export const studentService = {
  getAll: async (params?: { department_id?: number; class_id?: number; search?: string }) => {
    const res = await api.get('/students', { params });
    return res.data;
  },
  getById: async (id: number) => {
    const res = await api.get(`/students/${id}`);
    return res.data;
  },
  create: async (data: any) => {
    const res = await api.post('/students', data);
    return res.data;
  },
  update: async (id: number, data: any) => {
    const res = await api.put(`/students/${id}`, data);
    return res.data;
  },
  delete: async (id: number) => {
    const res = await api.delete(`/students/${id}`);
    return res.data;
  },
  importCsv: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await api.post('/students/import-csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },
  exportCsv: async (departmentId?: number) => {
    const res = await api.get('/students/export-csv', {
      params: departmentId ? { department_id: departmentId } : undefined,
      responseType: 'blob',
    });
    triggerBlobDownload(res.data, 'students_export.csv', 'text/csv');
  },
};

export const faceService = {
  enroll: async (studentId: number, images: { image_base64: string; pose_label?: string }[], consent: boolean) => {
    const res = await api.post('/faces/enroll', {
      student_id: studentId,
      images,
      biometric_consent: consent,
    });
    return res.data;
  },
  getProfile: async (studentId: number) => {
    const res = await api.get(`/faces/${studentId}`);
    return res.data;
  },
  deleteProfile: async (studentId: number) => {
    const res = await api.delete(`/faces/${studentId}`);
    return res.data;
  },
};

export const recognitionService = {
  verifyFrame: async (imageBase64: string, sessionId?: number, requireLiveness = true) => {
    const res = await api.post('/recognition/verify-frame', {
      image_base64: imageBase64,
      session_id: sessionId,
      require_liveness: requireLiveness,
    });
    return res.data;
  },
  checkLiveness: async (imageBase64: string) => {
    const res = await api.post('/recognition/liveness', {
      image_base64: imageBase64,
    });
    return res.data;
  },
};

export const attendanceService = {
  getSessions: async (params?: { department_id?: number; course_id?: number; status_filter?: string }) => {
    const res = await api.get('/attendance/sessions', { params });
    return res.data;
  },
  createSession: async (data: any) => {
    const res = await api.post('/attendance/sessions', data);
    return res.data;
  },
  startSession: async (id: number) => {
    const res = await api.post(`/attendance/sessions/${id}/start`);
    return res.data;
  },
  pauseSession: async (id: number) => {
    const res = await api.post(`/attendance/sessions/${id}/pause`);
    return res.data;
  },
  stopSession: async (id: number) => {
    const res = await api.post(`/attendance/sessions/${id}/stop`);
    return res.data;
  },
  markAttendance: async (data: { session_id: number; student_id: number; marked_by?: string; notes?: string }) => {
    const res = await api.post('/attendance/mark', data);
    return res.data;
  },
  getRecords: async (params?: { session_id?: number; student_id?: number; status_filter?: string }) => {
    const res = await api.get('/attendance/records', { params });
    return res.data;
  },
  getStudentRecords: async (studentId: number) => {
    const res = await api.get(`/attendance/student/${studentId}`);
    return res.data;
  },
  requestCorrection: async (data: { attendance_record_id: number; new_status: string; reason: string }) => {
    const res = await api.post('/attendance/corrections', data);
    return res.data;
  },
};

export const analyticsService = {
  getDashboardKpis: async () => {
    const res = await api.get('/analytics/dashboard');
    return res.data;
  },
  getDailyTrends: async (days = 14) => {
    const res = await api.get('/analytics/daily', { params: { days } });
    return res.data;
  },
  getDepartmentStats: async () => {
    const res = await api.get('/analytics/departments');
    return res.data;
  },
  getLowAttendanceWarnings: async (threshold = 75.0) => {
    const res = await api.get('/analytics/low-attendance', { params: { threshold } });
    return res.data;
  },
};

export const facultyService = {
  getAll: async (departmentId?: number) => {
    const res = await api.get('/faculty', { params: { department_id: departmentId } });
    return res.data;
  },
  create: async (data: any) => {
    const res = await api.post('/faculty', data);
    return res.data;
  },
  delete: async (id: number) => {
    const res = await api.delete(`/faculty/${id}`);
    return res.data;
  },
};

export const departmentService = {
  getAll: async () => {
    const res = await api.get('/departments');
    return res.data;
  },
  create: async (data: any) => {
    const res = await api.post('/departments', data);
    return res.data;
  },
};

export const courseService = {
  getAll: async (departmentId?: number) => {
    const res = await api.get('/courses', { params: { department_id: departmentId } });
    return res.data;
  },
};

export const classService = {
  getAll: async (params?: { department_id?: number; course_id?: number }) => {
    const res = await api.get('/classes', { params });
    return res.data;
  },
};

export const reportService = {
  exportPdf: async (sessionId?: number) => {
    const res = await api.get('/reports/export/pdf', {
      params: sessionId ? { session_id: sessionId } : undefined,
      responseType: 'blob',
    });
    triggerBlobDownload(res.data, `attendance_session_${sessionId || 'summary'}.pdf`, 'application/pdf');
  },
  exportExcel: async (sessionId?: number) => {
    const res = await api.get('/reports/export/excel', {
      params: sessionId ? { session_id: sessionId } : undefined,
      responseType: 'blob',
    });
    triggerBlobDownload(
      res.data,
      `attendance_session_${sessionId || 'summary'}.xlsx`,
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    );
  },
  exportCsv: async (sessionId?: number) => {
    const res = await api.get('/reports/export/csv', {
      params: sessionId ? { session_id: sessionId } : undefined,
      responseType: 'blob',
    });
    triggerBlobDownload(res.data, `attendance_session_${sessionId || 'summary'}.csv`, 'text/csv');
  },
};

export const auditService = {
  getLogs: async (skip = 0, limit = 100) => {
    const res = await api.get('/audit/logs', { params: { skip, limit } });
    return res.data;
  },
};

