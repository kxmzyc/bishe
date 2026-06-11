package com.bishefactory.generated.backend.service.impl;

import com.bishefactory.generated.backend.dto.AppointmentInventoryControlRequest;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlResult;
import com.bishefactory.generated.backend.service.AppointmentInventoryControlService;
import com.bishefactory.generated.backend.service.HospitalAppointmentDomainService;
import org.springframework.stereotype.Service;

@Service
public class AppointmentInventoryControlServiceImpl implements AppointmentInventoryControlService {

    private final HospitalAppointmentDomainService domainService;

    public AppointmentInventoryControlServiceImpl(HospitalAppointmentDomainService domainService) {
        this.domainService = domainService;
    }

    @Override
    public AppointmentInventoryControlResult execute(AppointmentInventoryControlRequest request) {
        return domainService.bookAppointment(request);
    }
}
