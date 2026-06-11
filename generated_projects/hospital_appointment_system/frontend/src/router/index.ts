import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
import SysUserView from '@/views/SysUserView.vue'
import PatientView from '@/views/PatientView.vue'
import DepartmentView from '@/views/DepartmentView.vue'
import DoctorView from '@/views/DoctorView.vue'
import DoctorScheduleView from '@/views/DoctorScheduleView.vue'
import ScheduleSlotView from '@/views/ScheduleSlotView.vue'
import AppointmentView from '@/views/AppointmentView.vue'
import MedicalRecordView from '@/views/MedicalRecordView.vue'
import MedicineView from '@/views/MedicineView.vue'
import PrescriptionView from '@/views/PrescriptionView.vue'
import PrescriptionItemView from '@/views/PrescriptionItemView.vue'
import AppointmentInventoryControlView from '@/views/AppointmentInventoryControlView.vue'
import DoctorScheduleConflictValidationView from '@/views/DoctorScheduleConflictValidationView.vue'
import VisitQueueOrderedView from '@/views/VisitQueueOrderedView.vue'


const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
    },
    {
      path: '/sys-user',
      name: 'sysUser',
      component: SysUserView,
    },
    {
      path: '/patient',
      name: 'patient',
      component: PatientView,
    },
    {
      path: '/department',
      name: 'department',
      component: DepartmentView,
    },
    {
      path: '/doctor',
      name: 'doctor',
      component: DoctorView,
    },
    {
      path: '/doctor-schedule',
      name: 'doctorSchedule',
      component: DoctorScheduleView,
    },
    {
      path: '/schedule-slot',
      name: 'scheduleSlot',
      component: ScheduleSlotView,
    },
    {
      path: '/appointment',
      name: 'appointment',
      component: AppointmentView,
    },
    {
      path: '/medical-record',
      name: 'medicalRecord',
      component: MedicalRecordView,
    },
    {
      path: '/medicine',
      name: 'medicine',
      component: MedicineView,
    },
    {
      path: '/prescription',
      name: 'prescription',
      component: PrescriptionView,
    },
    {
      path: '/prescription-item',
      name: 'prescriptionItem',
      component: PrescriptionItemView,
    },
    {
      path: '/feature/appointment-inventory-control',
      name: 'appointmentInventoryControl',
      component: AppointmentInventoryControlView,
    },
    {
      path: '/feature/doctor-schedule-conflict-validation',
      name: 'doctorScheduleConflictValidation',
      component: DoctorScheduleConflictValidationView,
    },
    {
      path: '/feature/visit-queue-ordered',
      name: 'visitQueueOrdered',
      component: VisitQueueOrderedView,
    },
  ],
})

export default router
