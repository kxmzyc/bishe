package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.DoctorScheduleConflictValidationRequest;
import com.bishefactory.generated.backend.dto.DoctorScheduleConflictValidationResult;
import com.bishefactory.generated.backend.service.DoctorScheduleConflictValidationService;
import com.bishefactory.generated.backend.service.HospitalAppointmentDomainService;
import org.springframework.stereotype.Service;

@Service
public class DoctorScheduleConflictValidationServiceImpl implements DoctorScheduleConflictValidationService {

    private final HospitalAppointmentDomainService domainService;

    public DoctorScheduleConflictValidationServiceImpl(HospitalAppointmentDomainService domainService) {
        this.domainService = domainService;
    }

    @Override
    public DoctorScheduleConflictValidationResult execute(DoctorScheduleConflictValidationRequest request) {
        return domainService.findAvailableSlots(request);
    }
}
