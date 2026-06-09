package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.entity.StudentScore;
import com.bishefactory.generated.backend.mapper.StudentScoreMapper;
import com.bishefactory.generated.backend.service.StudentScoreService;
import org.springframework.stereotype.Service;

@Service
public class StudentScoreServiceImpl extends ServiceImpl<StudentScoreMapper, StudentScore> implements StudentScoreService {
}
