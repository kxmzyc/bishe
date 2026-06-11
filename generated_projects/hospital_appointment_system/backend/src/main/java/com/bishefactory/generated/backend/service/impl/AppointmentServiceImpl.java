package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.dto.AppointmentInventoryControlResult;
import com.bishefactory.generated.backend.entity.Appointment;
import com.bishefactory.generated.backend.mapper.AppointmentMapper;
import com.bishefactory.generated.backend.service.AppointmentService;
import com.bishefactory.generated.backend.service.HospitalAppointmentDomainService;
import java.util.Map;
import org.springframework.stereotype.Service;

@Service
public class AppointmentServiceImpl extends ServiceImpl<AppointmentMapper, Appointment> implements AppointmentService {

    private final HospitalAppointmentDomainService domainService;

    public AppointmentServiceImpl(HospitalAppointmentDomainService domainService) {
        this.domainService = domainService;
    }

    @Override
    public AppointmentInventoryControlResult cancelAppointment(Long id, Map<String, Object> payload) {
        return domainService.cancelAppointment(id, payload);
    }
}
