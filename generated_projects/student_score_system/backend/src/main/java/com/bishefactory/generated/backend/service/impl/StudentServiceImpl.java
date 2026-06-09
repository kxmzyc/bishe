package com.bishefactory.generated.backend.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.bishefactory.generated.backend.entity.Student;
import com.bishefactory.generated.backend.mapper.StudentMapper;
import com.bishefactory.generated.backend.service.StudentService;
import org.springframework.stereotype.Service;

@Service
public class StudentServiceImpl extends ServiceImpl<StudentMapper, Student> implements StudentService {
}
