package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.entity.Reservation;
import com.bishefactory.generated.backend.mapper.ReservationMapper;
import com.bishefactory.generated.backend.service.ReservationService;
import org.springframework.stereotype.Service;

@Service
public class ReservationServiceImpl extends ServiceImpl<ReservationMapper, Reservation> implements ReservationService {
}
